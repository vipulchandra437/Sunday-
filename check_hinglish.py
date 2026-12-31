#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
from sunday.core.semantic_validator import _CUES
import re

test_requests = [
    ('open calculator', '\u0915\u093f\u0938\u0915\u094d\u092f\u093e \u0915\u093f\u0938\u0915\u094d\u092f\u093e'),
    ('show RAM', '\u0930\u093e\u091c \u092b\u093e\u0907\u0932'),
    ('increase volume', '\u0905\u0939\u093f\u0924\u093e\u0936\u093e \u092b\u093e\u0907\u0932'),
    ('open notepad', '\u092e\u0947\u091f\u0930\u093e \u0915\u093f\u0928\u093e'),
]

with open('hinglish_results.txt', 'w', errors='replace') as f:
    for name, req in test_requests:
        f.write(f'Request: {req[:40]!r}\n')
        for pattern_name, pattern in sorted(_CUES.items()):
            try:
                if pattern.search(req):
                    f.write(f'  {pattern_name}: MATCH\n')
            except:
                pass
        f.write('\n')

print('Results written to hinglish_results.txt')
with open('hinglish_results.txt', 'r', errors='replace') as fr:
    print(fr.read())
