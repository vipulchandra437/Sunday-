#!/usr/bin/env python3
# Add missing Hinglish target questions for RAM and volume categories

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the _TARGET_QUESTIONS dict and add entries before the closing brace
# The dict has entries from ('note', 'en') through ('app', 'hinglish')
# The closing brace is followed by _TARGET_ARG_FAMILIES

# I'll add the new entries by replacing the newline before _TARGET_ARG_FAMILIES
# Current: ...    ("app", "hinglish"): "Aap kaunsa app kholna chahte hain?",\n}\n\n_TARGET_ARG_FAMILIES
# New:     ...    ("app", "hinglish"): "Aap kaunsa app kholna chahte hain?",\n    ("ram", "hinglish"): "RAM kitna hai?",\n    ("volume", "hinglish"): "Volume badhna chahte hain?",\n}\n\n_TARGET_ARG_FAMILIES

# Find the position right before _TARGET_ARG_FAMILIES
target = '\\n\\n_TARGET_ARG_FAMILIES'
replace_with = '''    ("ram", "hinglish"): "RAM kitna hai?",
    ("volume", "hinglish"): "Volume badhna chahte hain?",\n}\n\n_TARGET_ARG_FAMILIES'''

if target in content:
    print('Found target position - replacing...')
    new_content = content.replace(target, replace_with)
    with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print('RAM and volume target questions added successfully')
else:
    print('Target string NOT found')
    # Try to find _TARGET_QUESTIONS and print what's around the end
    idx = content.find('_TARGET_QUESTIONS: dict')
    if idx >= 0:
        # Print the last 200 chars of the dict
        section = content[idx:idx+2000]
        # Find the last '),'
        last_paren = section.rfind('),')
        if last_paren >= 0:
            print('Last entries around:')
            print(section[last_paren-100:last_paren+100])