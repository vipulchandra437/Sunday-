import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _cues, _CUES

# Debug: check which patterns match what
test_texts = [
    b'\u092e\u0947\u091f\u0930\u093e \u0915\u093f\u0928\u093e'.decode('utf-8'),  # notepad kholo
    b'\u0915\u093f\u0938\u0915\u094d\u092f\u093e \u0915\u093f\u0938\u0915\u094d\u092f\u093e'.decode('utf-8'),  # calculator kholo
    b'\u0930\u093e\u091c \u092b\u093e\u0907\u0932'.decode('utf-8'),  # RAM kitna
    b'\u0905\u0939\u093f\u0924\u093e\u0936\u093e \u092b\u093e\u0907\u0932'.decode('utf-8'),  # volume badhao
]

print('=== Checking which cue patterns match ===')
for text in test_texts:
    print(f'Text: {text!r}')
    cues = _cues(text)
    matched = [name for name, pattern in _CUES.items() if pattern.search(text)]
    print(f'  Matched patterns: {matched}')
    print(f'  All cues: {cues}')
    print()

# Now check specific patterns
print('=== Specific pattern checks ===')
# Check the "apps" pattern with calculator
apps_pattern = _CUES["apps"]
print(f'apps pattern: {apps_pattern.pattern}')
print(f'  matches calculator: {apps_pattern.search("\u0915\u093f\u0938\u0915\u094d\u092f\u093e")}')
print(f'  matches notepad: {apps_pattern.search("\u092e\u0947\u091f\u0930\u093e")}')

# Check the "open" pattern
open_pattern = _CUES["open"]
print(f'open pattern: {open_pattern.pattern}')
print(f'  matches kholo: {open_pattern.search("\u0915\u093f\u0938\u0915\u094d\u092f\u093e")}')
print(f'  matches khol: {open_pattern.search("\u0915\u093f\u0938")}')  
print(f'  matches chalu: {open_pattern.search("\u0915\u093f\u0932\u0947")}')

# Check the "memory" pattern
memory_pattern = _CUES["memory"]
print(f'memory pattern: {memory_pattern.pattern}')
print(f'  matches ram: {memory_pattern.search("ram")}')
print(f'  matches memori: {memory_pattern.search("\u092e\u0930\u093e\u091c")}')

# Check the "volume" pattern
volume_pattern = _CUES["volume"]
print(f'volume pattern: {volume_pattern.pattern}')
print(f'  matches volume: {volume_pattern.search("volume")}')
print(f'  matches awaaz: {volume_pattern.search("\u0905\u0939\u093f\u0924\u093e")}')

print()
print('=== Devanagari character check ===')
print('नोटपैड chars:', [hex(ord(c)) for c in '\u092e\u0947\u091f\u0930\u093e'])
print('कैलकुलेटर chars:', [hex(ord(c)) for c in '\u0915\u093f\u0938\u0915\u094d\u092f\u093e'])
print('राम chars:', [hex(ord(c)) for c in '\u0930\u093e\u091c'])
print('आवाज chars:', [hex(ord(c)) for c in '\u0905\u0939\u093f\u0924\u093e'])
