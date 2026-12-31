import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _cues, _CUES, _tokens

# Test Hindi deterministic routing - do these cues match?
# Use explicit Hindi strings
notepad_hindi = '\u092e\u0947\u091f\u0930\u093e \u0915\u093f\u0928\u093e'  # notepad kholo
calculator_hinglish = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e \u0915\u093f\u0938\u0915\u094d\u092f\u093e'  # calculator kholo
ram_hinglish = '\u0930\u093e\u091c \u092b\u093e\u0907\u0932'  # RAM kitna
volume_hindi = '\u0905\u0939\u093f\u0924\u093e\u0936\u093e \u092b\u093e\u0907\u0932'  # volume badhao

test_texts = [
    ('notepad_hindi', notepad_hindi),
    ('calculator_hinglish', calculator_hinglish),
    ('ram_hinglish', ram_hinglish),
    ('volume_hindi', volume_hindi),
]

print('=== Cue matching for Hindi requests ===')
for name, text in test_texts:
    cues = _cues(text)
    # Find matched patterns
    matched = []
    for pattern_name, pattern in _CUES.items():
        if pattern.search(text):
            matched.append(pattern_name)
    print(f'{name}: cues={cues}, matched={matched}')

print()
print('=== Checking specific patterns manually ===')
# Check each pattern against each text
for pattern_name, pattern in _CUES.items():
    for name, text in test_texts:
        if pattern.search(text):
            print(f'{pattern_name} matches {name}: {text[:30]!r}')

print()
print('=== Token analysis ===')
for name, text in test_texts:
    tokens = _tokens(text)
    print(f'{name} tokens: {tokens}')

print()
print('=== Devanagari character codes ===')
for name, text in test_texts:
    codes = [hex(ord(c)) for c in text if '\u0900' <= c <= '\u097F']
    print(f'{name} Dev chars: {codes}')
