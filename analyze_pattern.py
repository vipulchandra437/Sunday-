#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    content = f.read()
idx = content.find(b'"apps"')
if idx >= 0:
    snippet = content[idx:idx+350]
    # Print hex for bytes 20-80
    print('Bytes 20-80:')
    for i in range(20, min(80, len(snippet))):
        c = snippet[i]
        if 32 <= c < 127:
            print('  %d: 0x%02x %s' % (i, c, chr(c)))
        else:
            print('  %d: 0x%02x (non-printable)' % (i, c))
    
    # Print bytes 80-130
    print('Bytes 80-130:')
    for i in range(80, min(135, len(snippet))):
        c = snippet[i]
        if 32 <= c < 127:
            print('  %d: 0x%02x %s' % (i, c, chr(c)))
        else:
            print('  %d: 0x%02x (non-printable)' % (i, c))
    
    # Print bytes 130-180
    print('Bytes 130-180:')
    for i in range(130, min(185, len(snippet))):
        c = snippet[i]
        if 32 <= c < 127:
            print('  %d: 0x%02x %s' % (i, c, chr(c)))
        else:
            print('  %d: 0x%02x (non-printable)' % (i, c))
    
    # Print bytes 180-230
    print('Bytes 180-230:')
    for i in range(180, min(235, len(snippet))):
        c = snippet[i]
        if 32 <= c < 127:
            print('  %d: 0x%02x %s' % (i, c, chr(c)))
        else:
            print('  %d: 0x%02x (non-printable)' % (i, c))
