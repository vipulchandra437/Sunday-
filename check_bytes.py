#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    content = f.read()
idx = content.find(b'"apps" re.compile')
if idx >= 0:
    snippet = content[idx:idx+250]
    print('Snippet (first 250 bytes):')
    # Print hex for first 50 bytes
    for i in range(min(50, len(snippet))):
        print('  %d: 0x%02x %s' % (i, snippet[i], chr(snippet[i]) if 32 <= snippet[i] < 127 else '.'))
else:
    print('Not found')
