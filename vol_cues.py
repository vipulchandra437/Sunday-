#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The _CUES dict should have entries like: "volume": re.compile(...)
# Let me find the _CUES dict opening
idx = content.find('_CUES: dict')
if idx >= 0:
    # Print a large section around the _CUES dict
    section = content[idx:idx+2000]
    # Keep only ASCII-safe characters and write to file
    with open('cues_section.txt', 'w', encoding='utf-8') as out:
        out.write(section[:1500])
    print('Cues section written (first 1500 chars)')
else:
    print('_CUES dict not found')