#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the volume _CUES entry
idx = content.find('"volume" re.compile')
if idx >= 0:
    lines = content.split('\n')
    with open('vol_lines.txt', 'w', encoding='utf-8') as out:
        for i in range(idx // 80, min(len(lines), idx // 80 + 3)):
            out.write('Line %d:' % (i+1) + ': ' + lines[i][:200] + '\n')
    print('Lines written to vol_lines.txt')
else:
    print('Not found')