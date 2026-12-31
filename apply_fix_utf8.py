#!/usr/bin/env python3
# Apply fixes using UTF-8 encoding (proven to work earlier)

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# NEW-001: _CUES["apps"] pattern - Devanagari first
old = 'r"(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"'
new = 'r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"'

if old in content:
    print('NEW-001: Old pattern found - replacing...')
    new_content = content.replace(old, new)
    with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print('NEW-001: Pattern replaced successfully')
else:
    print('NEW-001: Old pattern NOT found')

# NEW-005: Volume pattern - add Hindi cues
old_vol = 'r\"(?<![A-Za-z])volume(?![A-Za-z])|आवाज|आवाज\"'
new_vol = 'r\"(?<![A-Za-z])volume(?![A-Za-z])|आवाज|वॉल्यूम|बढ़ाओ|बढ़ाव|\\\xd0\\\xd1\\\u0932\\\u093e|बढ़ाने\"'

# Hmm, the Hindi Devanagari in the new string needs to be proper UTF-8
# Let me use the actual Devanagari characters
new_vol = 'r\"(?<![A-Za-z])volume(?![A-Za-z])|आवाज|वॉल्यूम|बढ़ाओ|बढ़ाव| बढ़ाने\"'

if old_vol in content:
    print('NEW-005: Old volume pattern found - replacing...')
    new_content = content.replace(old_vol, new_vol)
    with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print('NEW-005: Volume pattern replaced successfully')
else:
    print('NEW-005: Old volume pattern NOT found')
    # Try to find what's there
    idx = content.find('(?<![A-Za-z])volume(?![A-Za-z])')
    if idx >= 0:
        print('Found volume pattern at position', idx)