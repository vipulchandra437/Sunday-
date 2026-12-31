#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    content = f.read()

# Find the apps pattern
idx = content.find(b'"apps": re.compile')
if idx >= 0:
    print('Found "apps": re.compile at byte', idx)
    # Print bytes 20-80
    snippet = content[idx:idx+200]
    for i in range(min(80, len(snippet))):
        c = snippet[i]
        if 32 <= c < 127:
            print('  byte %d: 0x%02x %s' % (i, c, chr(c)))
        elif c == 0x0d:
            print('  byte %d: CR' % i)
        elif c == 0x0a:
            print('  byte %d: LF' % i)
        else:
            print('  byte %d: 0x%02x' % (i, c))
else:
    print('Not found')