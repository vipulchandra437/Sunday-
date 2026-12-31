#!/usr/bin/env python3
import sys, re
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _CUES

p = _CUES['apps']

# Read the pattern from file to avoid encoding issues
with open('pattern_actual.txt', 'r', encoding='utf-8') as f:
    pat = f.read()

# Write pattern info to a safe file
with open('pat_info.txt', 'w', encoding='utf-8') as f:
    # Write each character with its code
    for i, c in enumerate(pat):
        f.write(f'{i}: U+{ord(c):04X}\n')

# Now test
print('=== Testing with actual Devanagari ===')
dev_notepad = 'नोटपैड खोलो'
dev_calculator = 'कैलकुलेटर खोले'
dev_ram = 'राम कितना'
dev_volume = 'आवाज बढ़ाओ'

eng_notepad = 'notepad'
eng_calculator = 'calculator'
eng_ram = 'RAM'
eng_volume = 'volume 5'

tests = [
    ('dev_notepad', dev_notepad),
    ('dev_calculator', dev_calculator),
    ('dev_ram', dev_ram),
    ('dev_volume', dev_volume),
    ('eng_notepad', eng_notepad),
    ('eng_calculator', eng_calculator),
    ('eng_ram', eng_ram),
    ('eng_volume', eng_volume),
]

for test_name, test in tests:
    m = re.search(pat, test)
    matched = m is not None
    if matched:
        print(f'{test_name} ({test[:30]!r}): match=YES, matched={m.group()!r}')
    else:
        print(f'{test_name} ({test[:30]!r}): match=NO')