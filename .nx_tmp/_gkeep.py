#!/usr/bin/env python3
"""One-time fix (run by workflow nx-keep.yml in the games repo):
Add the old-save script to every lesson page, before all other scripts.
"""
import os
import re

TAG = (b'<script src="https://glaxyias.github.io/study-tools/'
       b'progress-keeper.js?v=20261224keep1"></script>')

root = 'lessons'
changed = 0
skipped = 0
for dirpath, dirnames, filenames in os.walk(root):
    dirnames.sort()
    for fname in sorted(filenames):
        if not fname.lower().endswith('.html'):
            continue
        path = os.path.join(dirpath, fname)
        rel = os.path.relpath(path, root).replace(os.sep, '/')
        if '/' not in rel:
            continue  # study-viewer.html and other top-level pages
        data = open(path, 'rb').read()
        if b'progress-keeper.js' in data:
            skipped += 1
            continue
        top = re.match(rb'^\s*<!doctype[^>]*>', data, re.I)
        if top:
            new_data = data[:top.end()] + TAG + data[top.end():]
        else:
            new_data = TAG + data
        with open(path, 'wb') as fh:
            fh.write(new_data)
        changed += 1

print('patched', changed, 'pages; already had script:', skipped)
assert changed >= 900, changed
assert skipped == 0, skipped

check = 0
for dirpath, dirnames, filenames in os.walk(root):
    for fname in filenames:
        if not fname.lower().endswith('.html'):
            continue
        path = os.path.join(dirpath, fname)
        rel = os.path.relpath(path, root).replace(os.sep, '/')
        if '/' not in rel:
            continue
        data = open(path, 'rb').read()
        assert TAG in data, 'missing tag in ' + path
        assert data.startswith(TAG) or re.match(rb'^\s*<!doctype[^>]*>', data, re.I), 'tag not first in ' + path
        check += 1
print('verified', check, 'lesson pages start with the old-save script')
