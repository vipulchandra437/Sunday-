#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# Find the "apps": re.compile section
# The pattern spans from line 195 to line 196
# Let me find the exact substring to replace

# Search for the specific pattern
target = 'कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'
if target in content:
    print('Target pattern FOUND - already reordered')
else:
    print('Target pattern NOT FOUND - need to reorder')
    
# Check current structure
idx = content.find('"apps": re.compile')
if idx >= 0:
    # Print the pattern area
    print('\nCurrent pattern area:')
    print(content[idx:idx+300])
    
# The current pattern has English first, then Devanagari
# We need to swap to Devanagari first

# Let me find and replace
old_pattern = '(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])|कैलकुलेटर|नोटपैड|ब्रेव'
new_pattern = 'कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'

if old_pattern in content:
    print('\nOld pattern found - will replace')
    new_content = content.replace(old_pattern, new_pattern)
    with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', errors='replace') as f:
        f.write(new_content)
    print('Replacement done')
else:
    print('Old pattern not found in content')
    # Debug: print what's actually there around the apps entry
    idx = content.find('"apps": re.compile')
    if idx >= 0:
        print('\nContent around "apps": re.compile:')
        print(content[idx:idx+250])
