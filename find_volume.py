#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    lines = f.readlines()
for i, line in enumerate(lines):
    lower = line.lower()
    if 'volume' in lower and 're.compile' in lower:
        print(f'Line {i+1}: {line.rstrip()[:200]}')
