#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _TARGET_QUESTIONS, _cues, _CUES

print('=== _TARGET_QUESTIONS entries ===')
for k, v in _TARGET_QUESTIONS.items():
    print(f'  {k}: {v}')

print()
print('=== Testing Hinglish clarification ===')
# Test that Hinglish commands trigger clarification questions
test_cmds = [
    'open calculator',
    'show RAM',
    'increase volume',
]

for cmd in test_cmds:
    cues = _cues(cmd)
    print(f'Command: {cmd}')
    print(f'  Cues: {list(cues.keys())}')
    # Check if any hinge question would be asked
    for (family, lang), question in _TARGET_QUESTIONS.items():
        # Simple check: if language is hinglish and command matches category
        if lang == 'hinglish':
            print(f'  Question for ({family}, hinglish): {question}')
    print()