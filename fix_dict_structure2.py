#!/usr/bin/env python3
# Fix the _CUES dict structure

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

lines = content.split('\n')

# Check line 200 (index 199)
line_200 = lines[199]
print('Line 200 stripped:', repr(line_200.strip()))

# Replace ')' with '}' on line 200 if it's just ')'
if line_200.strip() == ')':
    lines[199] = '}\n'
    print('Replaced line 200 with }')
else:
    print('Line 200 is:', repr(line_200.strip()))

# Write the fixed content
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', errors='replace') as f:
    f.write(''.join(lines))

print('Structure fix applied')
