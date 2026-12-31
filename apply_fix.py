#!/usr/bin/env python3
# Apply the NEW-001 fix: reorder _CUES["apps"] pattern so Devanagari comes first

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    data = f.read()

# The old pattern (English first)
old_pattern = b'"apps": re.compile(\r\n        r"(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"\r\n    ),'

# The new pattern (Devanagari first)
# Devanagari: कैलकुलेटर|नोटपैड|ब्रेव in UTF-8
devanagari = 'कैलकुलेटर|नोटपैड|ब्रेव'
new_pattern_str = devanagari + '|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'
new_pattern = '\"apps\": re.compile(\r\n        r\"' + new_pattern_str + '\"\r\n    ),'

# Check if old pattern exists
if old_pattern in data:
    print('Old pattern found - replacing...')
    new_data = data.replace(old_pattern, new_pattern.encode('utf-8'))
    with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'wb') as f:
        f.write(new_data)
    print('Pattern replaced successfully')
else:
    print('Old pattern NOT found - checking what\'s there...')
    # Print what's around the apps pattern
    idx = data.find(b'\"apps\": re.compile')
    if idx >= 0:
        snippet = data[idx:idx+150]
        # Print as safely as possible
        for i in range(min(50, len(snippet))):
            c = snippet[i]
            if 32 <= c < 127:
                print('  byte %d: %s' % (i, chr(c)), end=' ')
            else:
                print('  byte %d: 0x%02x' % (i, c), end=' ')
        print()