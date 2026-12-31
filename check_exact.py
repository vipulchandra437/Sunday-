#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    content = f.read()

# Find the apps pattern
idx = content.find(b'\"apps\": re.compile')
if idx >= 0:
    # Print bytes around it
    snippet = content[idx:idx+100]
    for i in range(min(50, len(snippet))):
        c = snippet[i]
        if 32 <= c < 127:
            print('  %d: %s' % (i, chr(c)), end=' ')
        else:
            print('  %d: 0x%02x' % (i, c), end=' ')
    print()
else:
    print('Not found')