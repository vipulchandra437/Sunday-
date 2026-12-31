#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    content = f.read()

# Find the English pattern
idx = content.find(b'(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])')
if idx >= 0:
    print('English pattern at byte', idx)
    # Print bytes around it
    snippet = content[idx-30:idx+150]
    # Print each byte
    for i in range(min(80, len(snippet))):
        c = snippet[i]
        if c == 0x0d:  # carriage return
            print('  byte %d: CR' % i)
        elif c == 0x0a:  # newline
            print('  byte %d: LF' % i)
        elif 32 <= c < 127:
            print('  byte %d: 0x%02x %s' % (i, c, chr(c)))
        else:
            print('  byte %d: 0x%02x' % (i, c))
