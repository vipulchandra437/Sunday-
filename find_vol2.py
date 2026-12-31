#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Search for volume pattern in _CUES
idx = content.find('"volume"')
print('"volume" found at', idx)

# Print surrounding context
if idx >= 0:
    snippet = content[idx-60:idx+150]
    # Write to file to avoid encoding issues
    with open('vol_snippet.txt', 'w', encoding='utf-8') as out:
        out.write(snippet)
    print('Snippet written to vol_snippet.txt')