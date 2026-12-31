#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    data = f.read()

# Check for Devanagari
dev_text = 'कैलकुलेटर'
dev_bytes = dev_text.encode('utf-8')
idx = data.find(dev_bytes)
if idx >= 0:
    print('Devanagari found at byte', idx)
    # Print surrounding bytes
    snippet = data[idx-10:idx+50]
    for i in range(min(50, len(snippet))):
        c = snippet[i]
        if 32 <= c < 127:
            print('  %d: %s' % (i, chr(c)), end=' ')
        else:
            print('  %d: 0x%02x' % (i, c), end=' ')
    print()
else:
    print('Devanagari NOT found in file')