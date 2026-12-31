#!/usr/bin/env python3
import sys, re
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _CUES

p = _CUES['apps']

# Read the pattern from file to avoid encoding issues
with open('pattern_actual.txt', 'r', encoding='utf-8') as f:
    pat = f.read()

# Test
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
    group_str = m.group() if m else 'N/A'
    # Avoid encoding issue by not using !r on the group
    print(f'{test_name}: match={matched}')
    if matched:
        print(f'  group={group_str[:30]}')

# Also test Devanagari-only alternatives (no English part)
print()
print('=== Testing Devanagari-only alternatives ===')
dev_only = 'कैलकुलेटर|नोटपैड|ब्रेव'
for test_name, test in [
    ('dev_notepad', dev_notepad),
    ('dev_calculator', dev_calculator),
    ('dev_ram', dev_ram),
    ('dev_volume', dev_volume),
    ('eng_notepad', eng_notepad),
    ('eng_calculator', eng_calculator),
]:
    m = re.search(dev_only, test)
    matched = m is not None
    group_str = m.group() if m else 'N/A'
    print(f'{test_name}: match={matched}')
    if matched:
        print(f'  group={group_str[:30]}')