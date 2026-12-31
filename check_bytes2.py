#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    content = f.read()
# Search for the apps pattern
idx = content.find(b'"apps"')
if idx >= 0:
    print('Found "apps" at byte position', idx)
    snippet = content[idx:idx+300]
    # Print hex for first 80 bytes
    for i in range(min(80, len(snippet))):
        print('  %d: 0x%02x' % (i, snippet[i]))
else:
    print('"apps" not found in binary')
