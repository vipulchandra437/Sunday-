#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _request_family, _target_family

# Test the family functions
tests = [
    ('notepad_hindi', 'नोटपैड खोलो'),
    ('calculator_hinglish', 'कैलकुलेटर खोले'),
    ('ram_hindi', 'राम कितना'),
    ('volume_hindi', 'आवाज बढ़ाओ'),
    ('eng_notepad', 'open calculator'),
    ('eng_volume', 'set volume 5'),
]

print('Family analysis:')
for name, t in tests:
    rf = _request_family(t)
    tf = _target_family(t, 'test_arg')
    # Avoid encoding issue by not printing the request text directly
    print(f'{name}: _request_family={rf}, _target_family={tf}')