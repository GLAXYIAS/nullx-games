#!/usr/bin/env python3
"""One-time fix (run by workflow nx-keep2.yml in the games repo):
1. Bump the old-save script address to keep2 on every lesson page.
2. On pages that begin with comments or whitespace before <!DOCTYPE html>,
   move the script tag after the doctype so the page keeps standards mode.
"""
import os
import re

OLD_TAG = (b'<script src="https://glaxyias.github.io/study-tools/'
           b'progress-keeper.js?v=20261224keep1"></script>')
NEW_TAG = (b'<script src="https://glaxyias.github.io/study-tools/'
           b'progress-keeper.js?v=20261224keep2"></script>')
PREFIX_DOCTYPE = re.compile(
    rb'^(?:\s|<!--[\s\S]*?(?:-->|--!>)|<\?[\s\S]*?\?>)*<!doctype[^>]*>', re.I)

root = 'lessons'
changed_url = 0
moved = 0
total = 0
for dirpath, dirnames, filenames in os.walk(root):
    dirnames.sort()
    for fname in sorted(filenames):
        if not fname.lower().endswith('.html'):
            continue
        path = os.path.join(dirpath, fname)
        rel = os.path.relpath(path, root).replace(os.sep, '/')
        if '/' not in rel:
            continue
        data = open(path, 'rb').read()
        total += 1
        if OLD_TAG in data:
            data = data.replace(OLD_TAG, NEW_TAG)
            changed_url += 1
        if data.startswith(NEW_TAG):
            rest = data[len(NEW_TAG):]
            match = PREFIX_DOCTYPE.match(rest)
            if match:
                data = rest[:match.end()] + NEW_TAG + rest[match.end():]
                moved += 1
        with open(path, 'wb') as fh:
            fh.write(data)

print('bumped script address on', changed_url, 'pages; moved tag after doctype on', moved, 'pages')
assert changed_url == total, (changed_url, total)
assert moved >= 120, moved

for dirpath, dirnames, filenames in os.walk(root):
    for fname in filenames:
        if not fname.lower().endswith('.html'):
            continue
        path = os.path.join(dirpath, fname)
        rel = os.path.relpath(path, root).replace(os.sep, '/')
        if '/' not in rel:
            continue
        data = open(path, 'rb').read()
        assert data.count(b'progress-keeper.js') == 1, path
        assert NEW_TAG in data, path
        assert b'20261224keep1' not in data, path
        if data.startswith(NEW_TAG):
            rest = data[len(NEW_TAG):]
            assert not PREFIX_DOCTYPE.match(rest), 'doctype still after tag in ' + path
print('verified', total, 'lesson pages')
