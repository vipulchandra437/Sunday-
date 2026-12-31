import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _CUES
import re

# Test specific pattern matching
notepad_hindi = '\u092e\u0947\u091f\u0930\u093e \u0915\u093f\u0928\u093e'  # notepad kholo
calculator_hinglish = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e \u0915\u093f\u0938\u0915\u094d\u092f\u093e'  # calculator kholo

print('=== Debug pattern matching ===')
print()

# Check the "apps" pattern
apps_pat = _CUES["apps"]
print(f'apps pattern string: {apps_pat.pattern}')
print(f'apps pattern flags: {apps_pat.flags}')
print()

# Test match
print(f'apps pattern matches notepad_hindi: {apps_pat.search(notepad_hindi)}')
print(f'apps pattern matches calculator_hinglish: {apps_pat.search(calculator_hinglish)}')
print()

# Check each alternative separately
# Alternative 1: English word-boundary patterns
eng_alt = r'(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'
print(f'English alt matches notepad_hindi: {re.search(eng_alt, notepad_hindi)}')
print(f'English alt matches calculator_hinglish: {re.search(eng_alt, calculator_hinglish)}')
print()

# Alternative 2: Devanagari patterns
dev_alt = 'कैलकुलेटर|नोटपैड|ब्रेव'
print(f'Devanagari alt matches notepad_hindi: {re.search(dev_alt, notepad_hindi)}')
print(f'Devanagari alt matches calculator_hinglish: {re.search(dev_alt, calculator_hinglish)}')
print()

# Check character by character
print('=== Character analysis ===')
print('notepad_hindi chars:')
for c in notepad_hindi:
    print(f'  {c!r} U+{ord(c):04X}')
print()
print('calculator_hinglish chars:')
for c in calculator_hinglish:
    print(f'  {c!r} U+{ord(c):04X}')
print()

# Check if "नोटपैड" is in the Hindi text
nopad = '\u092e\u0947\u091f\u0930\u093e'
print(f'नोटपैड in notepad_hindi: {nopad in notepad_hindi}')
print(f'calculator in calculator_hinglish: {"calculator" in calculator_hinglish.lower()}')

# Check the actual bytes/encoding
print()
print('=== Encoding check ===')
print('notepad_hindi encode:', notepad_hindi.encode('utf-8'))
print('calculator_hinglish encode:', calculator_hinglish.encode('utf-8'))
