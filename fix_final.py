#!/usr/bin/env python3
# Apply NEW-001 fix: reorder _CUES["apps"] pattern so Devanagari comes first
# Read as text, replace the pattern string, write back as text

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# The exact old pattern string in the file
old = 'r"(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"'
new = 'r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"'

print('Old pattern length:', len(old))
print('New pattern length:', len(new))

if old in content:
    print('Old pattern found - replacing...')
    new_content = content.replace(old, new)
    with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', errors='replace') as f:
        f.write(new_content)
    print('Pattern string replaced successfully')
else:
    print('Old pattern NOT found in text content')
    # Try to find it
    idx = content.find('(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])')
    if idx >= 0:
        print('Found at position', idx)
        # Print context
        start = max(0, idx - 30)
        end = min(len(content), idx + 100)
        print('Context:', repr(content[start:end]))
    else:
        print('Pattern not found at all')