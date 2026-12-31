#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _cues, _CUES, _requested_actions

# Test Hinglish requests that should match cues but currently don't
hinglish_requests = [
    ('open calculator', '\u0915\u093f\u0938\u0915\u094d\u092f\u093e \u0915\u093f\u0938\u0915\u094d\u092f\u093e'),
    ('show RAM', '\u0930\u093e\u091c \u092b\u093e\u0907\u0932'),
    ('increase volume', '\u0905\u0939\u093f\u0924\u093e\u0936\u093e \u092b\u093e\u0907\u0932'),
    ('open notepad', '\u092e\u0947\u091f\u0930\u093e \u0915\u093f\u0928\u093e'),
]

print('=== Hinglish cue matching ===')
for name, req in hinglish_requests:
    cues = _cues(req)
    matched = [n for n, p in _CUES.items() if p.search(req)]
    # Also check requested_actions
    try:
        actions = _requested_actions(req, {'category': 'action', 'commands': [], 'restrictions': [], 'ambiguity': None})
    except Exception as e:
        actions = []
    print(f'{name}:')
    print(f'  cues matched: {matched}')
    print(f'  actions count: {len(actions)}')
    if actions:
        print(f'  first action: {actions[0]}')
    print()
