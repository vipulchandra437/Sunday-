import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _CUES
import re

notepad_hindi = '\u092e\u0947\u091f\u0930\u093e \u0915\u093f\u0928\u093e'  # notepad kholo
calculator_hinglish = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e \u0915\u093f\u0938\u0915\u094d\u092f\u093e'  # calculator kholo

print('=== Debug pattern matching ===')
print()

# English part: (?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])
eng_part = r'(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'

# Devanagari part  
dev_part = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e|\u092e\u0947\u091f\u0930\u093e|\u0915\u093e\u0928\u093e'

print('eng_part matches notepad_hindi:', re.search(eng_part, notepad_hindi))
print('eng_part matches calculator_hinglish:', re.search(eng_part, calculator_hinglish))

print('dev_part matches notepad_hindi:', re.search(dev_part, notepad_hindi) is not None)  
print('dev_part matches calculator_hinglish:', re.search(dev_part, calculator_hinglish) is not None)

# Test the actual _CUES pattern search
print()
print('_CUES["apps"].search(notepad_hindi):', _CUES["apps"].search(notepad_hindi) is not None)
print('_CUES["apps"].search(calculator_hinglish):', _CUES["apps"].search(calculator_hinglish) is not None)

# Check flags
print()
print('_CUES["apps"].flags:', _CUES["apps"].flags)

# Test the devnagari alt without word boundaries
dev_alt_simple = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e'
print()
print('Simple dev Part matches calculator_hinglish:', dev_alt_simple in calculator_hinglish)
print('नोटपैड simple in notepad_hindi:', '\u092e\u0947\u091f\u0930\u093e' in notepad_hindi)

# Test with re.IGNORECASE
print()
print('eng_part with IGNORECASE:', re.search(eng_part, notepad_hindi, re.I) is not None)
print('dev_part with IGNORECASE:', re.search(dev_part, notepad_hindi, re.I) is not None)

# Check what the actual _CUES patterns look like by iterating
print()
print('=== All _CUES patterns ===')
for name, pattern in sorted(_CUES.items()):
    # Just print the pattern source info without trying to encode the whole pattern
    print(f'  {name}: pattern compiled, length={len(pattern.pattern)}')
