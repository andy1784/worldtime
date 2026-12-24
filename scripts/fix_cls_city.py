#!/usr/bin/env python3
"""Fix CLS on all city pages.

1. Add height: 400px to .current-time-card (prevents card from growing when live time loads)
2. Add inline style="height: 400px;" to the card div
3. Fix duplicate style attribute on .live-time paragraph
"""
import os

TIME_DIR = '/home/kaliuser/worldtime/time'

def patch_file(filepath):
    with open(filepath, encoding='utf-8', errors='ignore') as f:
        html = f.read()

    original = html
    changed = False

    # 1. Fix duplicate style attribute on .live-time
    old_live = 'style="min-height: 2.5rem;" style="min-height:2.5rem"'
    new_live = 'style="min-height: 2.5rem;"'
    if old_live in html:
        html = html.replace(old_live, new_live)
        changed = True

    # 2a. Full template: .current-time-card { min-height: 400px; } -> height: 400px
    old_css_full = '.current-time-card { min-height: 400px; }'
    new_css_full = '.current-time-card { height: 400px; }'
    if old_css_full in html:
        html = html.replace(old_css_full, new_css_full)
        changed = True

    # 2b. Full template inline: style="min-height: 400px;" -> style="height: 400px;"
    old_inline_full = 'class="current-time-card" style="min-height: 400px;"'
    new_inline_full = 'class="current-time-card" style="height: 400px;"'
    if old_inline_full in html:
        html = html.replace(old_inline_full, new_inline_full)
        changed = True

    # 3a. Minified template: add height:400px to .current-time-card CSS rule
    # Find .current-time-card{...text-align:center} and add height:400px before closing }
    old_css_min = '.current-time-card{background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);color:#fff;padding:clamp(20px,5vw,30px);border-radius:12px;margin:16px 0;text-align:center}'
    new_css_min = '.current-time-card{background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);color:#fff;padding:clamp(20px,5vw,30px);border-radius:12px;margin:16px 0;text-align:center;height:400px}'
    if old_css_min in html:
        html = html.replace(old_css_min, new_css_min)
        changed = True

    # 3b. Minified template: add inline style to card div
    old_inline_min = '<div class="current-time-card" role="region" aria-label="Live clock for'
    new_inline_min = '<div class="current-time-card" style="height: 400px;" role="region" aria-label="Live clock for'
    if old_inline_min in html:
        html = html.replace(old_inline_min, new_inline_min)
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
