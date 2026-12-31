#!/usr/bin/env python3
# Apply NEW-002 fix: Add Hinglish target questions for missing categories

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The _TARGET_QUESTIONS dict is around line 726
# I need to add more (category, language) -> Hindi question entries

# Find the _TARGET_QUESTIONS dict
idx = content.find('_TARGET_QUESTIONS: dict')
if idx >= 0:
    # Print the _TARGET_QUESTIONS dict content (first 400 chars)
    section = content[idx:idx+400]
    print('Current _TARGET_QUESTIONS section:')
    print(section)
else:
    print('_TARGET_QUESTIONS not found')