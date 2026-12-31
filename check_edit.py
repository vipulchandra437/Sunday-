with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()
idx = content.find('"apps"')
if idx >= 0:
    print('Found "apps" at position', idx)
    print('Context:')
    print(content[idx:idx+200])
else:
    print('"apps" not found')
