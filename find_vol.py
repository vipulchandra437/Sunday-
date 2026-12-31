#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Search for volume pattern in _CUES
# The _CUES dict has entries like: "volume": re.compile(...)
idx = content.find('"volume"')
print('"volume" found at', idx)

# Print surrounding context
if idx >= 0:
    snippet = content[idx-50:idx+200]
    # Print as safely as possible
    for i in range(min(50, len(snippet))):
        c = snippet[i]
        if 32 <= c < 127:
            print('  %d: %s' % (i, chr(c)), end=' ')
        else:
            print('  %d: 0x%02x' % (i, c), end=' ')
    print()