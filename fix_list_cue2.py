#!/usr/bin/env python3
path = r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py'
with open(path, 'r', encoding='utf-8', errors='replace') as f:
    content = f.read()

old = '''    "list": re.compile(
        r"(?<![A-Za-z])(?:list|show|display|titles|what|which)(?![A-Za-z])"
        r"|dikhao|दिखाओ|दिखा",
        re.I,
    ),'''
if old in content:
    print('FOUND')
    new = '''    "list": re.compile(
        r"(?<![A-Za-z])(?:list|show|display|titles|what|which)(?![A-Za-z])"
        r"|dikhao|दिखाओ|दिखा|लिस्ट|सूची",
        re.I,
    ),'''
    content2 = content.replace(old, new)
    with open(path, 'w', encoding='utf-8', errors='replace') as f:
        f.write(content2)
    print('REPLACED')
else:
    print('NOT FOUND')
    idx = content.find('"list": re.compile(')
    end = content.find('),', idx)
    print(repr(content[idx:end+2])[:300])