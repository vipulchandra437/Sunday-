import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
import re
from sunday.core.semantic_validator import _CUES

# Minimal test: just the Devanagari alternation
dev_alt = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e|\u092e\u0947\u091f\u0930\u093e|\u0915\u093e\u0928\u093e'

pure_notepad = '\u092e\u0947\u091f\u0930\u093e'
pure_calc = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e'

print('=== Minimal Devanagari alternation test ===')
print('dev_alt constructed OK')
print('pure_notepad length:', len(pure_notepad))
print('pure_calc length:', len(pure_calc))
print()

sr1 = re.search(dev_alt, pure_notepad)
print('re.search(dev_alt, pure_notepad):', sr1 is not None)
sr2 = re.search(dev_alt, pure_calc)
print('re.search(dev_alt, pure_calc):', sr2 is not None)
print()

# Test with re.IGNORECASE
print('re.search(dev_alt, pure_notepad, re.I):', re.search(dev_alt, pure_notepad, re.I) is not None)
print('re.search(dev_alt, pure_calc, re.I):', re.search(dev_alt, pure_calc, re.I) is not None)
print()

# Test: what if we compile the pattern separately?
pattern = re.compile(dev_alt)
print('Compiled pattern.search(pure_notepad):', pattern.search(pure_notepad) is not None)
print('Compiled pattern.search(pure_calc):', pattern.search(pure_calc) is not None)
print()

# Test: what about the full _CUES["apps"] pattern?
full_pattern = _CUES["apps"].pattern
print('Full _CUES["apps"].pattern compiled OK, length:', len(full_pattern))
sr3 = _CUES["apps"].search(pure_notepad)
print('_CUES["apps"].search(pure_notepad):', sr3 is not None)
sr4 = _CUES["apps"].search(pure_calc)
print('_CUES["apps"].search(pure_calc):', sr4 is not None)
print()

# Test: What if we use re.search directly with the full pattern?
print('Direct re.search with full pattern:')
sr5 = re.search(full_pattern, pure_notepad)
print('  re.search(full_pattern, pure_notepad):', sr5 is not None)
sr6 = re.search(full_pattern, pure_calc)
print('  re.search(full_pattern, pure_calc):', sr6 is not None)
print()

# Test: What if we compile the pattern ourselves with the same flags?
flags = _CUES["apps"].flags
print('flags:', flags)
my_pattern = re.compile(full_pattern, flags=flags)
print('my_pattern.search(pure_notepad):', my_pattern.search(pure_notepad) is not None)
print('my_pattern.search(pure_calc):', my_pattern.search(pure_calc) is not None)
print()

# Test: What if we remove the word-boundary part and just use Devanagari?
dev_only = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e|\u092e\u0947\u091f\u0930\u093e|\u0915\u093e\u0928\u093e'
print('Test: dev_only pattern')
sr7 = re.search(dev_only, pure_notepad)
print('  re.search(dev_only, pure_notepad):', sr7 is not None)
sr8 = re.search(dev_only, pure_calc)
print('  re.search(dev_only, pure_calc):', sr8 is not None)
