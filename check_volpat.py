#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the volume pattern
idx = content.find('\"volume\" re.compile')
if idx >= 0:
    # Print the line
    lines = content.split('\n')
    for i in range(idx // 80, min(len(lines), idx // 80 + 3)):
        print('Line %d:' % (i+1), lines[i][:200] if i < len(lines) else 'EMPTY')
else:
    print('Not found')