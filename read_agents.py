#!/usr/bin/env python3
import sys
try:
    with open(r'D:\Project Work\sunday\AGENTS.md', 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()
    with open('agents_read.txt', 'w', encoding='utf-8', errors='replace') as out:
        out.write(content[:5000])
    print('Read first 5000 chars of AGENTS.md')
except Exception as e:
    print(f'Error: {e}')