#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# The English pattern we found
old = '(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])|कैलकुलेटर|नोटपैड|ब्रेव'
new = 'कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'

# Check if old pattern exists
if old in content:
    print('Old pattern FOUND - will replace')
    new_content = content.replace(old, new)
    with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', errors='replace') as f:
        f.write(new_content)
    print('Replacement done')
else:
    print('Old pattern NOT FOUND in string content')
    # Try binary search
    import re as re_mod
    # Find the pattern area
    idx = content.find('(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])')
    if idx >= 0:
        print('English pattern at byte', idx)
        # Print bytes around it
        snippet = content[idx-20:idx+150]
        # Just show the structure
        print('Snippet bytes around pattern:')
        for i in range(min(50, len(snippet))):
            c = snippet[i]
            if 32 <= c < 127:
                print('  byte %d: %s' % (i, chr(c)))
            else:
                print('  byte %d: 0x%02x' % (i, c))
