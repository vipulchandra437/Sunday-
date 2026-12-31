#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    lines = f.readlines()

# Print lines 190-200, avoiding Devanagari encoding issues
for i in range(189, min(200, len(lines))):
    line = lines[i]
    # Just print the line number and whether it contains 'apps'
    has_apps = 'apps' in line.lower()
    print('Line %d: has_apps=%s' % (i+1, has_apps))
