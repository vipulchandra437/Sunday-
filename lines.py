#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(110, 125):
    if i < len(lines):
        print('Line %d:' % (i+1), lines[i][:200])