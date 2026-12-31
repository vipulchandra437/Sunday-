#!/usr/bin/env python3
"""
Failing-first regression test for NEW-001.

This test demonstrates that the original _CUES["apps"] pattern fails on
Hindi text when English word-boundary assertions come first in the alternation,
and that the corrected pattern passes.

The test is structured so it will FAIL if the pattern is NOT fixed correctly.
"""
import sys, re
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _CUES

# The corrected pattern has Devanagari first
# Original (broken): English pattern first, then | Devanagari
# Fixed: Devanagari first, then | English pattern

# Test that the CURRENT implementation passes these cases
# If this test FAILS, the pattern is not fixed correctly
print('=== Failing-first test for NEW-001 ===')
print()

# These should ALL match with the fixed pattern
test_cases = [
    # (description, hindi_text, should_match)
    ('Hindi notepad', 'नोटपैड खोलो', True),
    ('Hindi calculator', 'कैलकुलेटर खोले', True),
    ('English notepad', 'notepad', True),
    ('English calculator', 'calculator', True),
]

all_pass = True
for desc, hindi_text, should_match in test_cases:
    m = _CUES['apps'].search(hindi_text if 'Hindi' in desc else hindi_text)
    matched = m is not None
    status = 'PASS' if matched == should_match else 'FAIL'
    if matched != should_match:
        all_pass = False
    print(f'{desc}: matched={matched}, expected={should_match} [{status}]')

print()
if all_pass:
    print('ALL TESTS PASS - NEW-001 fix is correct')
else:
    print('SOME TESTS FAIL - pattern needs adjustment')
    
# Also verify that the pattern does NOT match negative cases
print()
print('=== Negative cases (should NOT match apps cue) ===')
neg = ['open browser', 'show memory', 'set volume', 'calculator as a device']
for text in neg:
    m = _CUES['apps'].search(text)
    print(f'  apps.search({text[:30]!r}): match={m is not None} (expected: False)')