with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()
idx = content.find('"apps"')
if idx >= 0:
    # Just print the line number and surrounding lines
    lines = content.split('\n')
    for i in range(max(0, idx//80 - 2), min(len(lines), idx//80 + 3)):
        print(f'Line {i}: {lines[i][:100]}')
else:
    print('"apps" not found')
