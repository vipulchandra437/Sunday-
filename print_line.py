#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    lines = f.readlines()
line = lines[194]
print('Line 195 length:', len(line))
# Print each character with its code
output = []
for i in range(min(150, len(line))):
    c = line[i]
    code = ord(c)
    if code < 128:
        output.append('%d: %s' % (i, c))
    else:
        output.append('%d: U+%04X' % (i, code))
with open(r'D:\Project Work\sunday\output.txt', 'w', errors='replace') as f:
    f.write('\n'.join(output))
print('Written to output.txt')
