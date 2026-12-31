#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _CUES

p = _CUES['apps']

# Write pattern to file
with open('pattern_actual.txt', 'w', encoding='utf-8') as f:
    f.write(p.pattern)

# Test the regex directly
import re

# Test cases
test_strings = [
    '\\u092e\\u0947\\u091f\\u0930\\u093e \\u0915\\u093f\\u0928\\u093e',  # notepad kholo
    '\\u0915\\u093f\\u0938\\u0915\\u094d\\u092f\\u093e \\u0915\\u093f\\u0938\\u0915\\u094d\\u092f\\u093e',  # calculator kholo
    'नोटपैड',  # just the word
    'कैलकुलेटर',  # just the word
]

# Also test the English pattern
eng_pattern = '(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'

print('=== Testing regex directly ===')
for test in test_strings:
    # Test with Devanagari pattern
    m = re.search(p.pattern, test)
    print(f'Devanagari pattern with {test[:30]!r}: match={m is not None}')
    if m:
        print(f'  Matched: {m.group()!r}')
    
    # Test with English pattern alone
    m2 = re.search(eng_pattern, test)
    print(f'English pattern with {test[:30]!r}: match={m2 is not None}')
    if m2:
        print(f'  Matched: {m2.group()!r}')

print()
print('=== Testing with just Devanagari alternatives ===')
dev_only = 'कैलकुलेटर|नोटपैड|ब्रेव'
for test in test_strings:
    m = re.search(dev_only, test)
    print(f'Devanagari only with {test[:30]!r}: match={m is not None}')
    if m:
        print(f'  Matched: {m.group()!r}')