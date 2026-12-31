#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    data = f.read()

# Find the English pattern
old_pat_bytes = b'(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'
idx = data.find(old_pat_bytes)
print('English pattern at byte', idx)

# Print bytes around it
snippet = data[idx-50:idx+150]
print('Bytes around pattern:')
for i in range(min(100, len(snippet))):
    c = snippet[i]
    if 32 <= c < 127:
        print('  %d: %s' % (i, chr(c)), end=' ')
    else:
        print('  %d: 0x%02x' % (i, c), end=' ')
print()

# Find the "apps": re.compile marker
idx2 = data.find(b'"apps": re.compile')
print('apps marker at byte', idx2)
snippet2 = data[idx2:idx2+150]
print('Bytes around apps marker:')
for i in range(min(50, len(snippet2))):
    c = snippet2[i]
    if 32 <= c < 127:
        print('  %d: %s' % (i, chr(c)), end=' ')
    else:
        print('  %d: 0x%02x' % (i, c), end=' ')
print()