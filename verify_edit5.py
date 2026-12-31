#!/usr/bin/env python3
import sys
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# Find line 8 and print it
lines = content.split('\n')
if len(lines) > 8:
    line = lines[8]
    print('Line 8 full:', repr(line[:200]))
    
# Also check lines 7-9
for i in range(7, min(10, len(lines))):
    line = lines[i]
    # Check if this line has the apps pattern
    if 're.compile' in line:
        print('Line %d contains re.compile' % i)
        # Find the pattern
        idx = line.find('re.compile')
        if idx >= 0:
            print('  Pattern starts at', idx)
            print('  Pattern excerpt:', repr(line[idx:idx+100]))
