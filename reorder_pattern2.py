#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# Find the "apps": re.compile section
idx = content.find('"apps": re.compile')
if idx >= 0:
    # Print the pattern area to a file
    snippet = content[idx:idx+300]
    with open(r'D:\Project Work\sunday\pattern_snapshot.txt', 'w', errors='replace') as out:
        out.write(snippet)
    print('Snapshot written to pattern_snapshot.txt')
else:
    print('"apps": re.compile not found')

# Check if target pattern exists
target = 'कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'
if target in content:
    print('Target pattern FOUND - already reordered')
else:
    print('Target pattern NOT FOUND')

# Check old pattern
old_pattern = '(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])|कैलकुलेटर|नोटपैड|ब्रेव'
if old_pattern in content:
    print('Old pattern found in content')
else:
    print('Old pattern not found in content')
