#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    lines = f.readlines()

# Print lines 195-197 fully - write to file
for i in [194, 195, 196]:
    line = lines[i]
    with open('D:/Project Work/sunday/pattern_line%d.txt' % (i+1), 'w', errors='replace') as out:
        out.write(line.rstrip())
    print('Written line', i+1)
