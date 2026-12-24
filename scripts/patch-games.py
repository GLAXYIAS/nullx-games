#!/usr/bin/env python3
"""Move the game pages from the old /UBG/ paths to the root site paths."""
import os
import sys

root = sys.argv[1] if len(sys.argv) > 1 else '.'

URL_REPLACEMENTS = [
    ('https://glaeesas.github.io/UBG/', 'https://glaxyias.github.io/'),
    ('http://glaeesas.github.io/UBG/', 'https://glaxyias.github.io/'),
    ('https://glaxyias.github.io/UBG/', 'https://glaxyias.github.io/'),
    ('http://glaxyias.github.io/UBG/', 'https://glaxyias.github.io/'),
    ('/UBG/', '/'),
]

SKIP_DIRS = {'.git', '.github', 'node_modules'}
errors = []
changed = []
leftover = []


def read_text(path):
    with open(path, 'rb') as f:
        data = f.read()
    if b'\x00' in data:
        return None
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError:
        return None


for dirpath, dirnames, filenames in os.walk(root):
    dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
    for name in sorted(filenames):
        full = os.path.join(dirpath, name)
        rel = os.path.relpath(full, root).replace(os.sep, '/')
        if rel == 'scripts/patch-games.py':
            continue
        text = read_text(full)
        if text is None:
            continue
        original = text
        for old, new in URL_REPLACEMENTS:
            text = text.replace(old, new)
        if text != original:
            if '/UBG/' in text:
                errors.append('still has /UBG/: ' + rel)
            try:
                with open(full, 'wb') as f:
                    f.write(text.encode('utf-8'))
            except Exception as exc:
                errors.append('write failed %s: %s' % (rel, exc))
                continue
            changed.append(rel)
        if '/UBG' in text:
            leftover.append(rel)

print('changed files: %d' % len(changed))
print('files still mentioning UBG (not the old link): %d' % len(leftover))
for rel in leftover[:20]:
    print('  ' + rel)
if errors:
    print('ERRORS:')
    for e in errors[:20]:
        print('  ' + e)
    sys.exit(1)
print('OK')
