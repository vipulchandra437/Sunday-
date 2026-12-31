#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _TARGET_QUESTIONS

# Write entries to file
with open('tq_verify.txt', 'w', encoding='utf-8') as f:
    for k, v in _TARGET_QUESTIONS.items():
        f.write(f'{k}: {v}\n')

print('Verified - check tq_verify.txt')