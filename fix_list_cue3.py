#!/usr/bin/env python3
path = r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py'
with open(path, 'r', encoding='utf-8', errors='replace') as f:
    content = f.read()

idx = content.find('"list": re.compile(')
end = content.find('),', idx)
block = content[idx:end+2]

# Replace the dikhao line
old = 'r"|dikhao|\u0926\u093f\u0916\u093e\u0913|\u0926\u093f\u0916\u093e",'
new = 'r"|dikhao|\u0926\u093f\u0916\u093e\u0913|\u0926\u093f\u0916\u093e|\u0932\u093f\u0938\u094d\u091f|\u0938\u0942\u091a\u0940",'
if old in block:
    new_block = block.replace(old, new)
    content = content[:idx] + new_block + content[end+2:]
    with open(path, 'w', encoding='utf-8', errors='replace') as f:
        f.write(content)
    print('REPLACED')
else:
    # try without trailing comma
    old2 = old.rstrip(',')
    new2 = new.rstrip(',')
    if old2 in block:
        new_block = block.replace(old2, new2)
        content = content[:idx] + new_block + content[end+2:]
        with open(path, 'w', encoding='utf-8', errors='replace') as f:
            f.write(content)
        print('REPLACED2')
    else:
        print('NOT FOUND')
        # debug
        with open('debug_block.txt', 'w', encoding='utf-8') as out:
            out.write(block)