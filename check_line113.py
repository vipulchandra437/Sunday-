#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
if 112 < len(lines):
    line = lines[112]
    # Write to file to avoid encoding issues
    with open('line113.txt', 'w', encoding='utf-8') as out:
        out.write(line)
    print('Line 113 written to line113.txt')
else:
    print('Line 112 does not exist')