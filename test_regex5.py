#!/usr/bin/env python3
import sys, re
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _CUES

p = _CUES['apps']

# Read the pattern from file
with open('pattern_actual.txt', 'r', encoding='utf-8') as f:
    pat = f.read()

# Test without encoding issues
dev_notepad = 'नोटपैड खोलो'
dev_calculator = 'कैलकुलेटर खोले'
dev_ram = 'राम कितना'
dev_volume = 'आवाज बढ़ाओ'

eng_notepad = 'notepad'
eng_calculator = 'calculator'
eng_ram = 'RAM'
eng_volume = 'volume 5'

results = {}
for test_name, test in [
    ('dev_notepad', dev_notepad),
    ('dev_calculator', dev_calculator),
    ('dev_ram', dev_ram),
    ('dev_volume', dev_volume),
    ('eng_notepad', eng_notepad),
    ('eng_calculator', eng_calculator),
    ('eng_ram', eng_ram),
    ('eng_volume', eng_volume),
]:
    m = re.search(pat, test)
    results[test_name] = m is not None
    # Print group safely
    if m:
        try:
            g = m.group().encode('utf-8').decode('utf-8')
        except:
            g = '<unprintable>'
        print(f'{test_name}: match=True, group={g[:20]!r}')
    else:
        print(f'{test_name}: match=False')

print()
print('=== Summary ===')
for k, v in results.items():
    print(f'  {k}: {v}')

# Also test the _cues function
print()
print('=== Testing _cues function ===')
from sunday.core.semantic_validator import _cues
cues_hindi_notepad = _cues(dev_notepad)
matched = [n for n, p in _CUES.items() if p.search(dev_notepad)]
print(f'_cues(notepad kholo): apps matched={("apps" in cues_hindi_notepad)}')
print(f'  all matched={cues_hindi_notepad}')

cues_eng_notepad = _cues(eng_notepad)
matched_eng = [n for n, p in _CUES.items() if p.search(eng_notepad)]
print(f'_cues(notepad): apps matched={("apps" in cues_eng_notepad)}')
print(f'  all matched={cues_eng_notepad}')