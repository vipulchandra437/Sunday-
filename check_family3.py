#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _request_family, _target_family

# Test the family functions
tests = [
    ('नोटपैड खोलो',),
    ('कैलकुलेटर खोले',),
    ('राम कितना',),
    ('आवाज बढ़ाओ',),
    ('open calculator',),
    ('set volume 5',),
]

print('Family analysis:')
for t in tests:
    rf = _request_family(t[0])
    tf = _target_family(t[0], 'test_arg')
    # Print without Devanagari in the f-string
    print('Test: _request_family=%s, _target_family=%s' % (rf, tf))