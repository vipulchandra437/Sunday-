#!/usr/bin/env python3
import sys, re
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _CUES

p = _CUES['apps']

# Read the pattern from file to avoid encoding issues
with open('pattern_actual.txt', 'r', encoding='utf-8') as f:
    pat = f.read()

print('Pattern:', pat[:80])

# Test with bytes to avoid encoding issues
test_bytes = [
    b'\\u092e\\u0947\\u091f\\u0930\\u093e \\u0915\\u093f\\u0928\\u093e',  # notepad kholo - but this is literal backslash-u
]

# Better: use actual Devanagari characters
dev_notepad = 'नोटपैड खोलो'
dev_calculator = 'कैलकुलेटर खोले'
dev_ram = 'राम कितना'
dev_volume = 'आवाज बढ़ाओ'

eng_notepad = 'notepad'
eng_calculator = 'calculator'
eng_ram = 'RAM'
eng_volume = 'volume 5'

print('=== Testing with actual Devanagari ===')
for test_name, test in [('dev_notepad', dev_notepad), ('dev_calculator', dev_calculator), 
                         ('dev_ram', dev_ram), ('dev_volume', dev_volume),
                         ('eng_notepad', eng_notepad), ('eng_calculator', eng_calculator),
                         ('eng_ram', eng_ram), ('eng_volume', eng_volume)]:
    m = re.search(p.pattern, test)
    print(f'{test_name} ({test[:30]!r}): match={m is not None}')
    if m:
        print(f'  Matched: {m.group()!r}')

# Also test Devanagari-only alternatives
print()
print('=== Testing Devanagari-only alternatives ===')
dev_only = 'कैलकुलेटर|नोटपैड|ब्रेव'
for test_name, test in [('dev_notepad', dev_notepad), ('dev_calculator', dev_calculator),
                        ('dev_ram', dev_ram), ('dev_volume', dev_volume),
                        ('eng_notepad', eng_notepad), ('eng_calculator', eng_calculator)]:
    m = re.search(dev_only, test)
    print(f'{test_name} ({test[:30]!r}): match={m is not None}')
    if m:
        print(f'  Matched: {m.group()!r}')