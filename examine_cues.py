#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    lines = f.readlines()

# Find the _CUES dict and apps pattern
for i, line in enumerate(lines):
    lower = line.lower()
    if 'apps' in lower and 're.compile' in lower:
        print('apps pattern at line %d:' % (i+1))
        print('  ', line.rstrip()[:200])
        # Show next few lines
        for j in range(i+1, min(i+6, len(lines))):
            print('  Line %d:' % (j+1), lines[j][:120] if j < len(lines) else '  EMPTY')
        break

# Also check the dict structure
print()
print('Checking _CUES dict structure...')
open_braces = 0
close_braces = 0
for i, line in enumerate(lines):
    open_braces += line.count('{')
    close_braces += line.count('}')
    if 'CUES' in line and 're.Pattern' in line:
        print('  _CUES dict starts at line %d' % (i+1))
        # Continue counting
        
print('Total open braces so far: %d, close: %d' % (open_braces, close_braces))