import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
import re
from sunday.core.semantic_validator import _CUES as v_cues

# Test the fix: put Devanagari alternatives first
fixed_pattern_str = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e|\u092e\u0947\u091f\u0930\u093e|\u0915\u093e\u0928\u093e|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'
fixed_pattern = re.compile(fixed_pattern_str, re.I)

pure_notepad = '\u092e\u0947\u091f\u0930\u093e'
pure_calc = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e'
english_notepad = 'notepad'
english_calc = 'calculator'

print('=== Fixed pattern test ===')
print()

sr1 = fixed_pattern.search(pure_notepad)
print('fixed_pattern.search(pure_notepad):', sr1 is not None)
sr2 = fixed_pattern.search(pure_calc)
print('fixed_pattern.search(pure_calc):', sr2 is not None)
sr3 = fixed_pattern.search(english_notepad)
print('fixed_pattern.search(english_notepad):', sr3 is not None)
sr4 = fixed_pattern.search(english_calc)
print('fixed_pattern.search(english_calc):', sr4 is not None)

print()
print('=== Original pattern for comparison ===')
orig_pattern_str = '(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])|कैलकुलेटर|नोटपैड|ब्रेव'
orig_pattern = re.compile(orig_pattern_str, re.I)
sr5 = orig_pattern.search(pure_notepad)
print('orig_pattern.search(pure_notepad):', sr5 is not None)
sr6 = orig_pattern.search(pure_calc)
print('orig_pattern.search(pure_calc):', sr6 is not None)

print()
if sr1 and sr2 and sr3 and sr6 and not sr5 and not sr6:
    print('FIX VERIFIED: Putting Devanagari alternatives first makes them match correctly')
    print('while English patterns still work for Latin text.')
else:
    print('Fix needs adjustment')
    print(f'  sr1 (Devanagari notepad): {sr1}')
    print(f'  sr2 (Devanagari calc): {sr2}')
    print(f'  sr3 (English notepad): {sr3}')
    print(f'  sr4 (English calc): {sr4}')
    print(f'  sr5 (orig Devanagari notepad): {sr5}')
    print(f'  sr6 (orig Devanagari calc): {sr6}')
