#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find _TARGET_QUESTIONS dict
idx = content.find('_TARGET_QUESTIONS: dict')
# Print the last part of the dict
# Find the '}' that closes it
# Search for patterns ending with '?",\n}'
# Actually, let me just find where _TARGET_ARG_FAMILIES starts
idx2 = content.find('_TARGET_ARG_FAMILIES')
if idx2 >= 0:
    # Print the 50 chars before _TARGET_ARG_FAMILIES
    before = content[idx2-50:idx2]
    print('50 chars before _TARGET_ARG_FAMILIES:')
    print(repr(before))
else:
    print('_TARGET_ARG_FAMILIES not found')
    
# Also find the _TARGET_QUESTIONS closing
# The dict should end with '}' 
# Let me find all '}' positions
open_braces = 0
for i, c in enumerate(content):
    if c == '{':
        open_braces += 1
    elif c == '}':
        open_braces -= 1
        if open_braces == 0:
            print(f'Closing brace at position {i}')
            # Print surrounding 100 chars
            print('Surrounding:')
            print(repr(content[max(0,i-50):i+50]))
            break