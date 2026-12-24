#!/usr/bin/env python3
"""Clean up landing pages: remove duplicate Article/FAQPage/BreadcrumbList,
then add exactly one of each with proper spacing."""
import os
import re
import json

REPO = '/home/kaliuser/worldtime'

# Schema definitions (with spaced separators for readability)
converter_schemas = {
    "Article": {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": "Time Zone Converter — Convert Between Any Two Cities | World Time Sync",
        "description": "Free time zone converter: pick two cities, see the instant time difference with DST handling. Share via link or embed as an iframe.",
        "articleSection": "Tools",
        "keywords": "time zone converter, convert time zones, time difference, world clock converter, time converter",
        "wordCount": 300,
        "timeRequired": "PT2M",
        "inLanguage": "en",
        "author": {"@type": "Organization", "name": "World Time Sync", "url": "https://worldtimessync.com"},
        "publisher": {"@type": "Organization", "name": "World Time Sync", "url": "https://worldtimessync.com", "logo": {"@type": "ImageObject", "url": "https://worldtimessync.com/logo.png", "width": 512, "height": 512}},
        "datePublished": "2026-01-01",
        "dateModified": "2026-12-22",
        "mainEntityOfPage": {"@type": "WebPage", "@id": "https://worldtimessync.com/converter"},
        "image": "https://worldtimessync.com/og-image.png"
    },
    "FAQPage": {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": "How does the time zone converter work?",
             "acceptedAnswer": {"@type": "Answer", "text": "Select two cities from the dropdown lists and the converter instantly shows the time difference between them, accounting for daylight saving time on both sides."}},
            {"@type": "Question", "name": "Can I embed the converter on my website?",
             "acceptedAnswer": {"@type": "Answer", "text": "Yes. Use the embed code below the converter to embed it as an iframe on any website. The embed includes a link back to World Time Sync."}},
            {"@type": "Question", "name": "Does the converter handle daylight saving time?",
             "acceptedAnswer": {"@type": "Answer", "text": "Yes. The converter automatically adjusts for DST rules in each city, so the time difference is always accurate year-round."}}
        ]
    },
    "BreadcrumbList": {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://worldtimessync.com/"},
            {"@type": "ListItem", "position": 2, "name": "Tools", "item": "https://worldtimessync.com/converter"},
            {"@type": "ListItem", "position": 3, "name": "Time Zone Converter", "item": "https://worldtimessync.com/converter"}
        ]
    }
}

world_clock_schemas = {
    "Article": {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": "World Clock — Current Time in Any City | World Time Sync",
        "description": "Check the current local time in any city worldwide. Live clock with UTC offset, DST schedule, and major city time comparisons.",
        "articleSection": "Tools",
        "keywords": "world clock, current time, local time, time zone, world time",
        "wordCount": 300,
        "timeRequired": "PT2M",
        "inLanguage": "en",
        "author": {"@type": "Organization", "name": "World Time Sync", "url": "https://worldtimessync.com"},
        "publisher": {"@type": "Organization", "name": "World Time Sync", "url": "https://worldtimessync.com", "logo": {"@type": "ImageObject", "url": "https://worldtimessync.com/logo.png", "width": 512, "height": 512}},
        "datePublished": "2026-01-01",
        "dateModified": "2026-12-22",
        "mainEntityOfPage": {"@type": "WebPage", "@id": "https://worldtimessync.com/world-clock"},
        "image": "https://worldtimessync.com/og-image.png"
    },
    "FAQPage": {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": "What is a world clock?",
             "acceptedAnswer": {"@type": "Answer", "text": "A world clock shows the current local time in multiple cities around the world simultaneously, accounting for different time zones and daylight saving time."}},
            {"@type": "Question", "name": "How accurate is the world clock?",
             "acceptedAnswer": {"@type": "Answer", "text": "The world clock uses your device's time with the IANA time zone database to calculate accurate local times for any city, including DST adjustments."}},
            {"@type": "Question", "name": "Can I add multiple cities to the world clock?",
             "acceptedAnswer": {"@type": "Answer", "text": "Yes. You can add and track multiple cities on the world clock page to compare their current local times side by side."}}
        ]
    },
    "BreadcrumbList": {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://worldtimessync.com/"},
            {"@type": "ListItem", "position": 2, "name": "Tools", "item": "https://worldtimessync.com/world-clock"},
            {"@type": "ListItem", "position": 3, "name": "World Clock", "item": "https://worldtimessync.com/world-clock"}
        ]
    }
}

tz_converter_schemas = {
    "Article": {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": "Time Zone Converter — Convert Between Time Zones | World Time Sync",
        "description": "Free time zone converter tool to convert between any two time zones worldwide. Instant results with DST handling.",
        "articleSection": "Tools",
        "keywords": "time zone converter, convert time zones, time difference, world clock converter",
        "wordCount": 250,
        "timeRequired": "PT2M",
        "inLanguage": "en",
        "author": {"@type": "Organization", "name": "World Time Sync", "url": "https://worldtimessync.com"},
        "publisher": {"@type": "Organization", "name": "World Time Sync", "url": "https://worldtimessync.com", "logo": {"@type": "ImageObject", "url": "https://worldtimessync.com/logo.png", "width": 512, "height": 512}},
        "datePublished": "2026-01-01",
        "dateModified": "2026-12-22",
        "mainEntityOfPage": {"@type": "WebPage", "@id": "https://worldtimessync.com/time-zone-converter"},
        "image": "https://worldtimessync.com/og-image.png"
    },
    "FAQPage": {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": "How do I use the time zone converter?",
             "acceptedAnswer": {"@type": "Answer", "text": "Select two time zones or cities and the converter instantly displays the time difference between them, accounting for daylight saving time."}},
            {"@type": "Question", "name": "Does the converter support all time zones?",
             "acceptedAnswer": {"@type": "Answer", "text": "Yes. The converter supports all IANA time zones worldwide, including half-hour and quarter-hour offsets."}}
        ]
    },
    "BreadcrumbList": {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://worldtimessync.com/"},
            {"@type": "ListItem", "position": 2, "name": "Tools", "item": "https://worldtimessync.com/time-zone-converter"},
            {"@type": "ListItem", "position": 3, "name": "Time Zone Converter", "item": "https://worldtimessync.com/time-zone-converter"}
        ]
    }
}


def clean_and_add_schemas(filepath, schemas):
    """Remove all Article/FAQPage/BreadcrumbList blocks, then add one of each
    after the WebPage schema block."""
    with open(filepath, encoding='utf-8') as f:
        html = f.read()

    original = html
    changed = False

    # Remove existing Article, FAQPage, BreadcrumbList JSON-LD blocks
    for schema_type in ['Article', 'FAQPage', 'BreadcrumbList']:
        # Match both spaced and unspaced @type
        pattern = r'<script type="application/ld\+json">\s*\{[^<]*"@type"\s*:\s*"' + schema_type + r'"[^<]*</script>'
        matches = list(re.finditer(pattern, html, re.DOTALL))
        for m in reversed(matches):
            html = html[:m.start()] + html[m.end():]
            changed = True

    # Find the WebPage schema block and insert new schemas after it
    m = re.search(r'<script type="application/ld\+json">\s*\{\s*"@context"\s*:\s*"https://schema\.org",\s*"@type"\s*:\s*"WebPage",[^<]*</script>', html, re.DOTALL)
    if m:
        ws_end = m.end()
        insertion = ''
        for st in ['Article', 'FAQPage', 'BreadcrumbList']:
            insertion += '\n<script type="application/ld+json">' + json.dumps(schemas[st], ensure_ascii=False) + '</script>'
        html = html[:ws_end] + insertion + html[ws_end:]
        changed = True

    if changed and html != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)
        return True
    return False


def main():
    pages = [
        (os.path.join(REPO, 'converter.html'), converter_schemas),
        (os.path.join(REPO, 'world-clock.html'), world_clock_schemas),
        (os.path.join(REPO, 'time-zone-converter.html'), tz_converter_schemas),
    ]
    for fp, schemas in pages:
        if clean_and_add_schemas(fp, schemas):
            print(f'UPDATED: {os.path.basename(fp)}')
        else:
            print(f'NO CHANGE: {os.path.basename(fp)}')


if __name__ == '__main__':
    main()
