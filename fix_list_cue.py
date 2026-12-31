#!/usr/bin/env python3
path = r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py'
with open(path, 'r', encoding='utf-8', errors='replace') as f:
    content = f.read()

old = '"list": re.compile('
idx = content.find(old)
end = content.find('),', idx)
block = content[idx:end+2]
with open('list_block.txt', 'w', encoding='utf-8', errors='replace') as out:
    out.write(repr(block))
print('ok')
print('idx=', idx)