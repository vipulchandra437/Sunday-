#!/usr/bin/env python3
# Apply NEW-002 fix: Add Hinglish target questions for missing categories

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The _TARGET_QUESTIONS dict is around line 726
# I need to add more (category, language) -> Hindi question entries

# Current structure (from the file):
# _TARGET_QUESTIONS: dict[tuple[str, str], str] = {
#     ('note', 'en'): ...,
#     ('note', 'hi'): ...,
#     ('note', 'hinglish'): ...,
#     ('file', 'en'): ...,
#     ('file', 'hi'): ...,
#     ('file', 'hinglish'): ...,
#     ('app', 'en'): ...,
#     ('app', 'hi'): ...,
#     ('app', 'hinglish'): ...,
# }

# I need to add more categories. Based on the per-case evidence, the missing Hinglish
# categories include calculator/math, RAM, volume/brightness.

# Let me find the exact location and current content
idx = content.find('_TARGET_QUESTIONS: dict')
if idx >= 0:
    # Print the _TARGET_QUESTIONS dict content
    # Find where it starts and ends
    section = content[idx:idx+500]
    print('Current _TARGET_QUESTIONS section:')
    print(section[:300])
else:
    print('_TARGET_QUESTIONS not found')

# Actually, let me just append new entries to the dict
# I need to find the closing '}' of the _TARGET_QUESTIONS dict

# Find the closing brace of _TARGET_QUESTIONS
# Search from the idx position
after_tq = content[idx:idx+1000]
# Find the closing '}' that matches the dict
# Count braces
open_b = after_tq.count('{')
close_b = after_tq.count('}')
print('Braces in section: open=%d, close=%d' % (open_b, close_b))

# Let me find where the _TARGET_QUESTIONS dict actually ends
# I'll search for patterns like "('app', etc."
print()
print('Searching for app entries...')
for term in [\"('app', 'en')\", \"('app', 'hi')\", \"('app', 'hinglish')\"]:
    if term in after_tq:
        print(f'  Found: {term}')
    else:
        print(f'  NOT found: {term}')