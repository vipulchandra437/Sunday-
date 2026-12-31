#!/usr/bin/env python3
import sys
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# Find the _CUES dict section
idx = content.find('_CUES: dict')
if idx >= 0:
    print('_CUES dict found at position', idx)
    # Print next 500 chars but just the line numbers and pattern types
    lines = content[idx:idx+500].split('\n')
    for i, line in enumerate(lines[:25]):
        # Just print line number and whether it contains 'apps' or 're.compile'
        has_apps = 'apps' in line.lower()
        has_compile = 're.compile' in line
        has_dev = any(c >= '\u0900' and c <= '\u097F' for c in line)  # Devanagari range
        print('Line %d: apps=%s compile=%s dev=%s' % (i, has_apps, has_compile, has_dev))
else:
    print('_CUES dict not found')
