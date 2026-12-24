#!/usr/bin/env python3
"""Add Article + FAQPage + BreadcrumbList schema to landing pages,
add embed code to converter.html, and defer GTM/AdSense."""
import os
import json
import re

REPO = '/home/kaliuser/worldtime'

# --- converter.html updates ---
CONVERTER = os.path.join(REPO, 'converter.html')

# Article schema for converter
converter_article = {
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
}

# FAQPage schema for converter
converter_faq = {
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
}

# BreadcrumbList schema for converter
converter_breadcrumb = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://worldtimessync.com/"},
        {"@type": "ListItem", "position": 2, "name": "Tools", "item": "https://worldtimessync.com/converter"},
        {"@type": "ListItem", "position": 3, "name": "Time Zone Converter", "item": "https://worldtimessync.com/converter"}
    ]
}

# Embed code HTML for converter
embed_code_html = '''
  <div class="embed-section" style="margin-top:24px;padding:16px;background:#f8fafc;border-radius:8px;border:1px solid #e2e8f0">
    <h3 style="margin-top:0;font-size:1rem">Embed this converter on your site</h3>
    <p style="font-size:0.85rem;color:#64748b;margin-bottom:12px">Copy and paste this code into your website's HTML:</p>
    <textarea id="wts-embed-code" style="width:100%;font-size:0.8rem;font-family:monospace;padding:8px;border:1px solid #cbd5e1;border-radius:4px;readonly">&lt;iframe src="https://worldtimessync.com/converter-embed.html?from=NYC&amp;to=LON" width="100%" height="400" style="border:none;border-radius:8px"&gt;&lt;/iframe&gt;</textarea>
    <button onclick="document.getElementById('wts-embed-code').select();document.execCommand('copy')" style="margin-top:8px;padding:8px 16px;font-size:0.85rem;background:#667eea;color:#fff;border:none;border-radius:4px;cursor:pointer">Copy embed code</button>
    <p style="font-size:0.75rem;color:#94a3b8;margin-top:8px">By embedding, you agree to include a link back to World Time Sync.</p>
  </div>
'''

def patch_converter():
    with open(CONVERTER, encoding='utf-8') as f:
        html = f.read()
    
    # Skip if Article schema already exists
    if '"@type": "Article"' in html:
        print('  SKIP (has Article): converter.html')
        return False
    
    original = html
    changed = False
    
    # 1. Add Article + FAQPage + BreadcrumbList schema after WebPage schema
    # Find the WebPage schema block and add after it
    webpage_schema = '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Time Zone Converter'
    if webpage_schema in html:
        article_script = '\n<script type="application/ld+json">' + json.dumps(converter_article, ensure_ascii=False, separators=(',', ':')) + '</script>'
        faq_script = '\n<script type="application/ld+json">' + json.dumps(converter_faq, ensure_ascii=False, separators=(',', ':')) + '</script>'
        breadcrumb_script = '\n<script type="application/ld+json">' + json.dumps(converter_breadcrumb, ensure_ascii=False, separators=(',', ':')) + '</script>'
        insertion = article_script + faq_script + breadcrumb_script
        html = html.replace(webpage_schema, webpage_schema + insertion)
        changed = True
    
    # 2. Add embed code section before the footer
    footer_pattern = '  <footer style="margin:24px 0 8px;padding-top:14px;border-top:1px solid #e5e7ea;font-size:0.85rem;color:#6b7280">'
    if footer_pattern in html:
        html = html.replace(footer_pattern, embed_code_html + '\n  ' + footer_pattern)
        changed = True
    
    # 3. Defer GTM/AdSense: change window.load to setTimeout(8000)
    old_gtm = 'window.addEventListener("load",function(){'
    new_gtm = 'setTimeout(function(){'
    if old_gtm in html:
        html = html.replace(old_gtm, new_gtm)
        # Also need to fix the closing }); to }, 8000);
        # Find the matching }); at the end of the GTM block
        gtm_end = '});</script>'
        # Replace the last occurrence of }); before </script> in the GTM block
        # The GTM block ends with '});</script>' right after the scripts
        # Let's find it by looking for the pattern near the end
        gtm_block_end = 'gtag("config","G-XCBTT7YSPY");";document.head.appendChild(g2);});</script>'
        if gtm_block_end in html:
            html = html.replace(gtm_block_end, 'gtag("config","G-XCBTT7YSPY");";document.head.appendChild(g2);}, 8000);</script>')
            changed = True
    
    if changed and html != original:
        with open(CONVERTER, 'w', encoding='utf-8') as f:
            f.write(html)
        print('  UPDATED: converter.html')
        return True
    print('  NO CHANGE: converter.html')
    return False


# --- world-clock.html updates ---
WORLD_CLOCK = os.path.join(REPO, 'world-clock.html')

world_clock_article = {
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
}

world_clock_faq = {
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
}

world_clock_breadcrumb = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://worldtimessync.com/"},
        {"@type": "ListItem", "position": 2, "name": "Tools", "item": "https://worldtimessync.com/world-clock"},
        {"@type": "ListItem", "position": 3, "name": "World Clock", "item": "https://worldtimessync.com/world-clock"}
    ]
}

def patch_world_clock():
    with open(WORLD_CLOCK, encoding='utf-8') as f:
        html = f.read()
    
    # Skip if Article schema already exists
    if '"@type": "Article"' in html:
        print('  SKIP (has Article): world-clock.html')
        return False
    
    original = html
    changed = False
    
    # Add Article + FAQPage + BreadcrumbList schema after WebPage schema
    m = re.search(r'<script type="application/ld\+json">\s*\{\s*"@context":\s*"https://schema\.org",\s*"@type":\s*"WebPage",[^<]*</script>', html, re.DOTALL)
    if m:
        ws = m.group(0)
        article_script = '\n<script type="application/ld+json">' + json.dumps(world_clock_article, ensure_ascii=False, separators=(',', ':')) + '</script>'
        faq_script = '\n<script type="application/ld+json">' + json.dumps(world_clock_faq, ensure_ascii=False, separators=(',', ':')) + '</script>'
        breadcrumb_script = '\n<script type="application/ld+json">' + json.dumps(world_clock_breadcrumb, ensure_ascii=False, separators=(',', ':')) + '</script>'
        insertion = article_script + faq_script + breadcrumb_script
        html = html.replace(ws, ws + insertion)
        changed = True
    old_gtm = 'window.addEventListener("load",function(){'
    if old_gtm in html:
        html = html.replace(old_gtm, 'setTimeout(function(){')
        # Fix closing
        gtm_end = 'gtag("config","G-XCBTT7YSPY");";document.head.appendChild(g2);});</script>'
        if gtm_end in html:
            html = html.replace(gtm_end, 'gtag("config","G-XCBTT7YSPY");";document.head.appendChild(g2);}, 8000);</script>')
        changed = True
    
    if changed and html != original:
        with open(WORLD_CLOCK, 'w', encoding='utf-8') as f:
            f.write(html)
        print('  UPDATED: world-clock.html')
        return True
    print('  NO CHANGE: world-clock.html')
    return False


# --- time-zone-converter.html updates ---
TZ_CONVERTER = os.path.join(REPO, 'time-zone-converter.html')

tz_converter_article = {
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
}

tz_converter_faq = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": [
        {"@type": "Question", "name": "How do I use the time zone converter?",
         "acceptedAnswer": {"@type": "Answer", "text": "Select two time zones or cities and the converter instantly displays the time difference between them, accounting for daylight saving time."}},
        {"@type": "Question", "name": "Does the converter support all time zones?",
         "acceptedAnswer": {"@type": "Answer", "text": "Yes. The converter supports all IANA time zones worldwide, including half-hour and quarter-hour offsets."}}
    ]
}

tz_converter_breadcrumb = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://worldtimessync.com/"},
        {"@type": "ListItem", "position": 2, "name": "Tools", "item": "https://worldtimessync.com/time-zone-converter"},
        {"@type": "ListItem", "position": 3, "name": "Time Zone Converter", "item": "https://worldtimessync.com/time-zone-converter"}
    ]
}

def patch_tz_converter():
    with open(TZ_CONVERTER, encoding='utf-8') as f:
        html = f.read()
    
    # Skip if Article schema already exists
    if '"@type": "Article"' in html:
        print('  SKIP (has Article): time-zone-converter.html')
        return False
    
    original = html
    changed = False
    
    # Add Article + FAQPage + BreadcrumbList schema after WebPage schema
    webpage_schema = '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage"'
    m = re.search(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "WebPage",[^<]*</script>', html)
    if m:
        ws = m.group(0)
        article_script = '\n<script type="application/ld+json">' + json.dumps(tz_converter_article, ensure_ascii=False, separators=(',', ':')) + '</script>'
        faq_script = '\n<script type="application/ld+json">' + json.dumps(tz_converter_faq, ensure_ascii=False, separators=(',', ':')) + '</script>'
        breadcrumb_script = '\n<script type="application/ld+json">' + json.dumps(tz_converter_breadcrumb, ensure_ascii=False, separators=(',', ':')) + '</script>'
        insertion = article_script + faq_script + breadcrumb_script
        html = html.replace(ws, ws + insertion)
        changed = True
    
    # Defer GTM/AdSense if present
    old_gtm = 'window.addEventListener("load",function(){'
    if old_gtm in html:
        html = html.replace(old_gtm, 'setTimeout(function(){')
        gtm_end = 'gtag("config","G-XCBTT7YSPY");";document.head.appendChild(g2);});</script>'
        if gtm_end in html:
            html = html.replace(gtm_end, 'gtag("config","G-XCBTT7YSPY");";document.head.appendChild(g2);}, 8000);</script>')
        changed = True
    
    if changed and html != original:
        with open(TZ_CONVERTER, 'w', encoding='utf-8') as f:
            f.write(html)
        print('  UPDATED: time-zone-converter.html')
        return True
    print('  NO CHANGE: time-zone-converter.html')
    return False


def main():
    print('Patching converter.html...')
    patch_converter()
    print('Patching world-clock.html...')
    patch_world_clock()
    print('Patching time-zone-converter.html...')
    patch_tz_converter()


if __name__ == '__main__':
    main()
