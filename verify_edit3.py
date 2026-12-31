#!/usr/bin/env python3
import sys
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# Find the _CUES dict section
idx = content.find('_CUES: dict')
if idx >= 0:
    print('_CUES dict found at position', idx)
    # Print next 500 chars
    substring = content[idx:idx+500]
    # Print each line
    lines = substring.split('\n')
    for i, line in enumerate(lines[:20]):
        # Print line number and first 80 chars (avoid Devanagari encoding issues)
        print('Line %d: %s' % (i, line[:80] if len(line) > 80 else line))
else:
    print('_CUES dict not found')
