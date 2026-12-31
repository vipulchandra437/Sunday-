#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _TARGET_QUESTIONS

# Print the entries
with open('tq_entries.txt', 'w', encoding='utf-8') as out:
    for k, v in _TARGET_QUESTIONS.items():
        out.write(f'{k}: {v}\n')

print('Done - check tq_entries.txt')