#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _CUES, _TARGET_QUESTIONS

print('_TARGET_QUESTIONS type:', type(_TARGET_QUESTIONS))
if hasattr(_TARGET_QUESTIONS, 'items'):
    for k, v in _TARGET_QUESTIONS.items():
        print(f'{k}: {v}')
else:
    print('_TARGET_QUESTIONS has no items attribute')
    # Print what we can
    print('Attributes:', dir(_TARGET_QUESTIONS)[:20])