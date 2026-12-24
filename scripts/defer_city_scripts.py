#!/usr/bin/env python3
"""Defer third-party scripts and React bundle on all city pages.

Simple string-based approach that handles all format variations.
"""
import os
import re

TIME_DIR = '/home/kaliuser/worldtime/time'


def find_matching_close(html, start_pos):
    """Find the position of the closing brace matching the opening brace
    at or after start_pos, accounting for nested braces but ignoring strings."""
    depth = 1  # Account for the opening brace we already found
    i = start_pos
    in_single = False
    in_double = False
    while i < len(html):
        c = html[i]
        if in_single:
            if c == '\\':
                i += 2
                continue
            if c == "'":
                in_single = False
        elif in_double:
            if c == '\\':
                i += 2
                continue
            if c == '"':
                in_double = False
        else:
            if c == "'":
                in_single = True
            elif c == '"':
                in_double = True
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return i
        i += 1
    return -1


def patch_file(filepath):
    with open(filepath, encoding='utf-8', errors='ignore') as f:
        html = f.read()

    original = html
    changed = False

    # 1. Remove setTimeout(4000) from React bundle loader
    old_timeout = "        setTimeout(function () { if (!loaded) loadApp(); }, 4000);\n"
    if old_timeout in html:
        html = html.replace(old_timeout, '')
        changed = True

    # 2. Find window.addEventListener('load', function() { ... }) blocks
    # that contain GTM or AdSense -> convert to setTimeout(8000)
    search_from = 0
    while True:
        idx = html.find("window.addEventListener('load',function()", search_from)
        if idx == -1:
            break

        brace_idx = html.find('{', idx)
        if brace_idx == -1:
            search_from = idx + 1
            continue

        close_idx = find_matching_close(html, brace_idx + 1)
        if close_idx == -1:
            search_from = idx + 1
            continue

        block = html[idx:close_idx + 1]
        if 'gtag/js' in block or 'adsbygoogle' in block or 'googletagmanager' in block:
            after_close = close_idx + 1
            if after_close < len(html) and html[after_close:after_close + 2] == ');':
                prefix = "setTimeout(function()"
                suffix = html[idx + len("window.addEventListener('load',function()"):close_idx + 1]
                new_block = prefix + suffix + ', 8000);'
                html = html[:idx] + new_block + html[after_close + 2:]
                changed = True
                search_from = idx + len(new_block)
            else:
                search_from = close_idx + 1
        else:
            search_from = close_idx + 1

    # 3. If setTimeout already wraps GTM but with wrong delay, change to 8000
    st_pattern = r'setTimeout\(function\(\) \{\n        var ga=document\.createElement\(\'script\'\).*?\}, (\d+)\);'
    m = re.search(st_pattern, html, re.DOTALL)
    if m:
        old_delay = m.group(1)
        if old_delay != '8000':
            full_match = m.group(0)
            old_close = '}, ' + old_delay + ');'
            new_close = '}, 8000);'
            html = html.replace(full_match, full_match.replace(old_close, new_close))
            changed = True

    # 4. Replace requestIdleCallback blocks -> setTimeout(8000)
    ric_start = html.find('var ric = window.requestIdleCallback')
    if ric_start != -1:
        script_start = html.rfind('<script>', 0, ric_start)
        if script_start != -1:
            ric_end = html.find('ric(loadIdleParties);', ric_start)
            if ric_end != -1:
                after_ric = html.find('});</script>', ric_end)
                if after_ric != -1:
                    block = html[script_start:after_ric + len('});</script>')]
                    if 'vercel-insights' in block or 'ahrefs' in block:
                        new_block = (
                            "    <script>\n"
                            "      setTimeout(function() {\n"
                            "        var vi = document.createElement('script');\n"
                            "        vi.defer = true;\n"
                            "        vi.src = 'https://cdn.vercel-insights.com/v1/script.js';\n"
                            "        document.head.appendChild(vi);\n"
                            "\n"
                            "        var ah = document.createElement('script');\n"
                            "        ah.async = true;\n"
                            "        ah.src = 'https://analytics.ahrefs.com/analytics.js';\n"
                            "        ah.dataset.key = 'hB1VYWuwb1i/f1d8re7P2A';\n"
                            "        document.head.appendChild(ah);\n"
                            "      }, 8000);\n"
                            "    </script>"
                        )
                        html = html[:script_start] + new_block + html[after_ric + len('});</script>'):]
                        changed = True

    if changed and html != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)
        return True
    return False


def main():
    files = sorted([f for f in os.listdir(TIME_DIR) if f.endswith('.html') and f != 'index.html'])
    updated = 0
    nochange = 0
    errors = 0
    for f in files:
        fp = os.path.join(TIME_DIR, f)
        try:
            if patch_file(fp):
                updated += 1
            else:
                nochange += 1
        except Exception as e:
            errors += 1
            print('  ERROR: %s - %s' % (f, e))
    print('Total city pages: %d' % len(files))
    print('Updated: %d' % updated)
    print('No change needed: %d' % nochange)
    print('Errors: %d' % errors)


if __name__ == '__main__':
    main()
