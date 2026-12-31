import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _CUES
import re

notepad_hindi = '\u092e\u0947\u091f\u0930\u093e \u0915\u093f\u0928\u093e'  # notepad kholo
calculator_hinglish = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e \u0915\u093f\u0938\u0915\u094d\u092f\u093e'  # calculator kholo

print('=== Debug pattern matching ===')
print()

# Check the "apps" pattern alternatives
# The pattern is: (?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])|कैलकुलेटर|नोटपैड|ब्रेव
# Let's test each part separately

# English part: (?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])
eng_part = r'(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'

# Devanagari part
dev_part = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e|\u092e\u0947\u091f\u0930\u093e|\u0915\u093e\u0928\u093e'

print(f'eng_part matches notepad_hindi: {re.search(eng_part, notepad_hindi)}')
print('eng_part matches calculator_hinglish:', re.search(eng_part, calculator_hinglish))

print()
print(f'dev_part matches notepad_hindi: {re.search(dev_part, notepad_hindi)}')  
print('dev_part matches calculator_hinglish:', re.search(dev_part, calculator_hinglish))

# Test the full pattern
full_pattern = _CUES["apps"].pattern
print()
print(f'Full apps pattern: {full_pattern}')

# Test match separately
print()
print('Match tests:')
print('  eng_part.search(notepad_hindi):', re.search(eng_part, notepad_hindi) is not None)
print('  eng_part.search(calculator_hinglish):', re.search(eng_part, calculator_hinglish) is not None)
print('  dev_part.search(notepad_hindi):', re.search(dev_part, notepad_hindi) is not None)
print('  dev_part.search(calculator_hinglish):', re.search(dev_part, calculator_hinglish) is not None)

# Also test the actual _CUES pattern search
print()
print('_CUES["apps"].search(notepad_hindi):', _CUES["apps"].search(notepad_hindi) is not None)
print('_CUES["apps"].search(calculator_hinglish):', _CUES["apps"].search(calculator_hinglish) is not None)

# Check if the pattern uses re.IGNORECASE
print()
print('_CUES["apps"].flags:', _CUES["apps"].flags)
