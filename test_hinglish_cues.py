#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _cues, _CUES

print('=== NEW-005: Hindi/Hinglish volume/browser cue testing ===')
print()

# Test Hindi volume
hindi_volume = 'आवाज बढ़ाओ'
hindi_browser = 'ब्राउजर खोलो'

# Test Hinglish volume
hinglish_volume = 'volume badhao'

# Test Hinglish browser
hinglish_browser = 'browser kholo'

eng_volume = 'volume 5'
eng_browser = 'open browser'

for test_name, test in [
    ('hindi_volume', hindi_volume),
    ('hindi_browser', hindi_browser),
    ('hinglish_volume', hinglish_volume),
    ('hinglish_browser', hinglish_browser),
    ('eng_volume', eng_volume),
    ('eng_browser', eng_browser),
]:
    cues = _cues(test)
    matched = [n for n, p in _CUES.items() if p.search(test)]
    print(f'{test_name}: matched={matched}')
    
print()
print('=== Detailed pattern matching ===')
# Test the raw patterns
import re
apps_pat = _CUES['apps'].pattern
volume_pat = _CUES['volume'].pattern
browser_pat = _CUES['browser'].pattern

test_strings = [
    ('हिन्दी volume', 'आवाज बढ़ाओ'),
    ('हिन्दी browser', 'ब्राउजर खोलो'),
    ('hinglish volume', 'volume badhao'),
    ('hinglish browser', 'browser kholo'),
    ('english volume', 'volume 5'),
    ('english browser', 'open browser'),
]

for name, test in test_strings:
    apps_m = re.search(apps_pat, test)
    vol_m = re.search(volume_pat, test)
    br_m = re.search(browser_pat, test)
    print(f'{name}: apps={apps_m is not None}, volume={vol_m is not None}, browser={br_m is not None}')
    if vol_m:
        print(f'  volume matched: {vol_m.group()!r}')
    if br_m:
        print(f'  browser matched: {br_m.group()!r}')