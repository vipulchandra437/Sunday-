#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Search for volume pattern
idx = content.find('volume')
print('volume found at', idx)

# Print surrounding context to a file
if idx >= 0:
    snippet = content[max(0, idx-50):idx+150]
    with open('vol_context.txt', 'w', encoding='utf-8') as out:
        out.write(snippet)
    print('Context written to vol_context.txt')