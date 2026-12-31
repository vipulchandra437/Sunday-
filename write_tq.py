#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the _TARGET_QUESTIONS dict
idx = content.find('_TARGET_QUESTIONS: dict')
if idx >= 0:
    # Write the section to a file
    section = content[idx:idx+500]
    with open('tq_section.txt', 'w', encoding='utf-8') as out:
        out.write(section)
    print('Written tq_section.txt')
else:
    print('_TARGET_QUESTIONS not found')