#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# Find the apps pattern
idx = content.find('"apps": re.compile')
if idx >= 0:
    # Print the pattern area
    print('Found apps pattern at position', idx)
    # Print surrounding 300 chars as safely as possible
    snippet = content[idx:idx+300]
    with open('apps_pattern_snapshot.txt', 'w', errors='replace') as out:
        out.write(snippet)
    print('Snapshot written')
else:
    print('Not found')
