#!/usr/bin/env python3
# Fix the syntax error in semantic_validator.py line 195

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# Find and fix the apps pattern line
# The issue is a mismatched parenthesis in the pattern
# Let me find the exact line and fix it

# Look for the apps pattern definition
idx = content.find('"apps": re.compile')
if idx >= 0:
    # Print the line
    lines = content.split('\n')
    for i in range(idx // 80, min(len(lines), idx // 80 + 3)):
        print('Line %d:' % (i+1), lines[i][:200])
else:
    print('Not found')
