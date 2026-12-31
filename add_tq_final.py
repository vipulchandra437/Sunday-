#!/usr/bin/env python3
# Add missing Hinglish target questions for RAM and volume categories

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the pattern: }\n\n_TARGET_ARG_FAMILIES
# with: }\n    ("ram", "hinglish"): "RAM kitna hai?",\n    ("volume", "hinglish"): "Volume badhna chahte hain?",\n}\n\n_TARGET_ARG_FAMILIES

old = '}\n\n_TARGET_ARG_FAMILIES'
new = '''    ("ram", "hinglish"): "RAM kitna hai?",
    ("volume", "hinglish"): "Volume badhna chahte hain?",\n}\n\n_TARGET_ARG_FAMILIES'''

if old in content:
    print('Found closing brace position - replacing...')
    new_content = content.replace(old, new)
    with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print('RAM and volume target questions added successfully')
else:
    print('Old string NOT found')
    # Try alternative
    old2 = '}\n\n_TARGET_ARG_FAMILIES'
    if old2 in content:
        print('Found with old2 - replacing...')
        new_content = content.replace(old2, new)
        with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', encoding='utf-8') as f:
            f.write(new_content)
        print('Added successfully via old2')
    else:
        print('Trying alternative...')
        # Just find and print what's there
        idx = content.find('}') 
        # Find the _TARGET_ARG_FAMILIES
        idx2 = content.find('_TARGET_ARG_FAMILIES')
        if idx2 >= 0:
            print('Position of _TARGET_ARG_FAMILIES:', idx2)
            # Print 30 chars before it
            print('30 chars before:', repr(content[idx2-30:idx2]))