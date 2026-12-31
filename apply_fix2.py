#!/usr/bin/env python3
# Apply the NEW-001 fix: reorder _CUES["apps"] pattern so Devanagari comes first

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# Find the apps pattern and replace just the pattern string
# The pattern is: r"(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"
# We need to replace it with: r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"

# Search for the pattern
old = 'r"(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"'
new = 'r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"'

if old in content:
    print('Old pattern string found - replacing...')
    new_content = content.replace(old, new)
    with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', errors='replace') as f:
        f.write(new_content)
    print('Pattern string replaced successfully')
else:
    print('Old pattern string NOT found')
    # Debug: find where the pattern actually is
    idx = content.find('(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])')
    if idx >= 0:
        print('Found English pattern at position', idx)
        # Print context
        start = max(0, idx - 30)
        end = min(len(content), idx + 100)
        print('Context:', repr(content[start:end][:100]))