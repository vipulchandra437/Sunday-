import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _CUES
import re

notepad_hindi = '\u092e\u0947\u091f\u0930\u093e \u0915\u093f\u0928\u093e'  # notepad kholo
calculator_hinglish = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e \u0915\u093f\u0938\u0915\u094d\u092f\u093e'  # calculator kholo
pure_notepad = '\u092e\u0947\u091f\u0930\u093e'  # just नोटपैड
pure_calc = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e'  # just कैलकुलेटर

print('=== Testing pattern matching ===')
print()

# Test 1: Does "नोटपैड" alone match the full _CUES["apps"] pattern?
print('Test 1: pure notepad in full pattern')
result1 = _CUES["apps"].search(pure_notepad)
print('  _CUES["apps"].search(pure_notepad):', result1)

# Test 2: Does "कैलकुलेटर" alone match?
print('Test 2: pure calc in full pattern')
result2 = _CUES["apps"].search(pure_calc)
print('  _CUES["apps"].search(pure_calc):', result2)

# Test 3: Does the Devanagari alt alone match?
print('Test 3: Devanagari alt alone')
dev_alt = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e|\u092e\u0947\u091f\u0930\u093e|\u0915\u093e\u0928\u093e'
print('  dev alt search pure_notepad:', re.search(dev_alt, pure_notepad) is not None)
print('  dev alt search pure_calc:', re.search(dev_alt, pure_calc) is not None)

# Test 4: Check the pattern source
print('Test 4: Pattern source analysis')
pattern_str = _CUES["apps"].pattern
print('  Full pattern:', pattern_str)
print('  Pattern type:', type(pattern_str))

# Test 5: Manual regex test
print('Test 5: Manual regex tests')
eng_part = r'(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'
print('  eng part matches pure_notepad:', re.search(eng_part, pure_notepad) is not None)
print('  eng part matches pure_calc:', re.search(eng_part, pure_calc) is not None)

dev_part = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e|\u092e\u0947\u091f\u0930\u093e|\u0915\u093e\u0928\u093e'
print('  dev part matches pure_notepad:', re.search(dev_part, pure_notepad) is not None)
print('  dev part matches pure_calc:', re.search(dev_part, pure_calc) is not None)

print('  pure_notepad contains देवानागरी सबस्ट्रिंग:', '\u092e\u0947\u091f\u0930\u093e' in pure_notepad)
print('  pure_calc contains कैलकुलेटर सबस्ट्रिंग:', '\u0915\u093f\u0938\u0915\u094d\u092f\u093e' in pure_calc)

# Test 6: What does the full pattern actually match?
print('Test 6: Full pattern match tests')
print('  Full pattern matches pure_notepad:', _CUES["apps"].search(pure_notepad) is not None)
print('  Full pattern matches pure_calc:', _CUES["apps"].search(pure_calc) is not None)
print('  Full pattern matches notepad_hindi:', _CUES["apps"].search(notepad_hindi) is not None)
print('  Full pattern matches calculator_hinglish:', _CUES["apps"].search(calculator_hinglish) is not None)

# Test 7: What if we use the pattern without the word-boundary assertions?
print('Test 7: Pattern without word boundaries')
no_eng = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e|\u092e\u0947\u091f\u0930\u093e|\u0915\u093e\u0928\u093e'
print('  No-eng pattern matches pure_notepad:', re.search(no_eng, pure_notepad) is not None)
print('  No-eng pattern matches pure_calc:', re.search(no_eng, pure_calc) is not None)
print('  No-eng pattern matches notepad_hindi:', re.search(no_eng, notepad_hindi) is not None)
print('  No-eng pattern matches calculator_hinglish:', re.search(no_eng, calculator_hinglish) is not None)

# Test 8: Check pattern flags
print('Test 8: Pattern flags')
print('  _CUES["apps"].flags:', _CUES["apps"].flags)
# re.IGNORECASE = 2**11 = 2048? No, let me just check
import re
print('  re.IGNORECASE:', re.IGNORECASE)
print('  _CUES flags == re.IGNORECASE:', _CUES["apps"].flags == re.IGNORECASE)
