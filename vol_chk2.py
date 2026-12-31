#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find any occurrence of "volume" in _CUES
idx = content.find('"volume"')
print('"volume" found at', idx)

# Print surrounding context safely
if idx >= 0:
    # Write context to file
    snippet = content[max(0, idx-80):idx+200]
    with open('vol_ctx2.txt', 'w', encoding='utf-8') as out:
        out.write(snippet)
    print('Context written')
else:
    print('Not found')