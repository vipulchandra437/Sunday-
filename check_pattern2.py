#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _CUES

# Check the apps pattern
p = _CUES['apps']
print('Pattern:', p.pattern[:100] if len(p.pattern) > 100 else p.pattern)
print('Pattern length:', len(p.pattern))

# Check if Devanagari is present
if 'कैलकुलेटर|नोटपैड|ब्रेव' in p.pattern:
    print('\nDevanagari found in pattern!')
else:
    print('\nDevanagari NOT found in pattern')

# Test Hindi
test_req = '\\u092e\\u0947\\u091f\\u0930\\u093e \\u0915\\u093f\\u0928\\u093e'
result = p.search(test_req)
print('Hindi notepad search result:', result is not None)