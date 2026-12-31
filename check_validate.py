#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Show lines around 787-795 where _TARGET_QUESTIONS is used
for i in range(783, 798):
    if i < len(lines):
        # Try to encode safely
        try:
            safe = lines[i].encode('ascii', errors='replace').decode('ascii')
        except:
            safe = '<<error>>'
        print(f'Line {i+1}: {safe[:120]}')