#!/usr/bin/env python3
import sys
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# Search for the apps pattern in _CUES
idx = content.find('"apps": re.compile')
if idx >= 0:
    print('EDIT CONFIRMED: "apps": re.compile found in file')
    # Print the pattern part
    start = idx
    end = start + 100
    substring = content[start:end]
    # Just print the length and first few chars we can handle
    print('Substring length:', len(substring))
else:
    print('EDIT NOT FOUND: "apps": re.compile not in file')

# Also check if the old pattern exists
old_pattern = '(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])|कैलकुलेटर|नोटपैड|ब्रेव'
if old_pattern in content:
    print('OLD PATTERN STILL PRESENT')
else:
    print('Old pattern not found (good)')

# Check new pattern
new_pattern = 'कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'
if new_pattern in content:
    print('NEW PATTERN PRESENT')
else:
    print('New pattern not found')
