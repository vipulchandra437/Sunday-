#!/usr/bin/env python3
path = r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py'
with open(path, 'r', encoding='utf-8', errors='replace') as f:
    content = f.read()

old = 'r"|dikhao|\u0926\u093f\u0916\u093e\u0913|\u0938\u0942\u091a\u0940",'
new = 'r"|dikhao|\u0926\u093f\u0916\u093e\u0913|\u0938\u0942\u091a\u0940|\u0932\u093f\u0938\u094d\u091f",'
if old in content:
    content = content.replace(old, new)
    with open(path, 'w', encoding='utf-8', errors='replace') as f:
        f.write(content)
    print('REPLACED')
else:
    print('NOT FOUND')