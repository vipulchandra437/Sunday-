with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# Find the _CUES dict entry for "apps"
idx = content.find('"apps": re.compile')
if idx >= 0:
    print('Found "apps": re.compile at position', idx)
    # Print 15 lines starting from this position
    lines = content.split('\n')
    for i in range(max(0, idx//80 - 1), min(len(lines), idx//80 + 15)):
        print(f'Line {i}: {lines[i][:120]}')
else:
    print('"apps": re.compile not found')

# Also try alternative search
if '"apps"' in content:
    print()
    print('"apps" IS in the file')
else:
    print('"apps" is NOT in the file')
