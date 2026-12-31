#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _CUES

# Check the apps pattern
p = _CUES['apps']
# Write pattern to file to avoid encoding issues
with open('pattern_check.txt', 'w', encoding='utf-8') as f:
    f.write(p.pattern)
print('Pattern written to file')

# Also check if Devanagari is present
with open('pattern_check.txt', 'r', encoding='utf-8') as f:
    pat = f.read()
if 'कैलकुलेटर|नोटपैड|ब्रेव' in pat:
    print('Devanagari found in pattern!')
else:
    print('Devanagari NOT found in pattern')

# Test Hindi
test_req = '\\u092e\\u0947\\u091f\\u0930\\u093e \\u0915\\u093f\\u0928\\u093e'
result = p.search(test_req)
print('Hindi notepad search result:', result is not None)
print('Matched groups:', result.group() if result else 'N/A')