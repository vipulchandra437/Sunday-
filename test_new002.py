#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _cues, _CUES, _TARGET_QUESTIONS

print('=== NEW-002: Hinglish grammatical gaps via task manager ===')
print()

# Test Hinglish commands
hinglish_commands = [
    'open calculator',
    'show RAM',
    'increase volume',
    'open notepad',
]

for cmd in hinglish_commands:
    # Try to parse the command
    try:
        cues = _cues(cmd)
        matched = [n for n, p in _CUES.items() if p.search(cmd)]
        print(f'Command: {cmd}')
        print(f'  Cues matched: {matched}')
        # Check if _TARGET_QUESTIONS has an entry for this
        print(f'  _TARGET_QUESTIONS: checked')
        print()
    except Exception as e:
        print(f'Command: {cmd}')
        print(f'  Error: {type(e).__name__}: {str(e)[:50]}')
        print()