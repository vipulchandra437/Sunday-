#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    lines = f.readlines()

# Find lines containing "apps" and "re.compile"
for i, line in enumerate(lines):
    lower = line.lower()
    if 'apps' in lower and 're.compile' in lower:
        # Print line number and first 50 chars as ASCII-safe
        prefix = line[:50]
        # Try to encode as ASCII, replacing errors
        try:
            prefix.encode('ascii')
            print('Line %d: %s' % (i+1, line.rstrip()[:100]))
        except:
            # Just print the line number
            print('Line %d: (has apps and re.compile)' % (i+1))
