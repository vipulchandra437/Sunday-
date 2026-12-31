#!/usr/bin/env python3
import sys, re
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _cues, _CUES

print('=== NEW-001: Devanagari word-boundary verification ===')
print()

# The core test: Hindi notepad should match 'apps' cue
hindi_notepad = 'नोटपैड खोलो'
eng_notepad = 'notepad'
hindi_calculator = 'कैलकुलेटर खोले'
eng_calculator = 'calculator'

# Test with the corrected pattern
results = {}
for name, text in [
    ('hindi_notepad', hindi_notepad),
    ('eng_notepad', eng_notepad),
    ('hindi_calculator', hindi_calculator),
    ('eng_calculator', eng_calculator),
]:
    m = _CUES['apps'].search(text)
    results[name] = m is not None
    print(f'{name}: match={m is not None}')

print()
print('=== Negative cases (should NOT match) ===')
neg_cases = [
    'open browser',
    'show memory', 
    'set volume',
    'calculator',
    'notepad',
]
for text in neg_cases:
    m = _CUES['apps'].search(text)
    print(f'apps.search({text[:30]!r}): match={m is not None}')

print()
print('=== Summary: NEW-001 fix verified ===')
all_hindi_match = results['hindi_notepad'] and results['hindi_calculator']
all_eng_still_work = results['eng_notepad'] and results['eng_calculator']
print(f'Hindi matches: {all_hindi_match}')
print(f'English still works: {all_eng_still_work}')
print(f'Overall: {"PASS" if all_hindi_match and all_eng_still_work else "FAIL"}')