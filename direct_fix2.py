#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    content = f.read()

# The apps pattern is somewhere in the file. Let me find it by searching for 'कैलकुलेटर'
idx = content.find(b'\u0915\u093f\u0938')  # कैलकुलेटर in UTF-8
if idx >= 0:
    print('Found कैलकुलेटर at byte', idx)
    # Print surrounding context
    snippet = content[idx-20:idx+150]
    # Print as hex
    for i in range(min(50, len(snippet))):
        print('  byte %d: 0x%02x' % (i, snippet[i]))
else:
    print('कैलकुलेटर not found')

# Also search for 'नोटपैड'
idx2 = content.find(b'\u092e\u0947\u091f\u0930\u093e')  # नोटपैड in UTF-8
if idx2 >= 0:
    print('Found नोटपैड at byte', idx2)
else:
    print('नोटपैड not found')
