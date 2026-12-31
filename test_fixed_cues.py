import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _cues, _CUES

# Test Hindi deterministic routing - do these cues match now?
hindi_requests = [
    ('notepad_hindi', '\u092e\u0947\u091f\u0930\u093e \u0915\u093f\u0928\u093e'),  # notepad kholo
    ('calculator_hinglish', '\u0915\u093f\u0938\u0915\u094d\u092f\u093e \u0915\u093f\u0938\u0915\u094d\u092f\u093e'),  # calculator kholo
    ('ram_hinglish', '\u0930\u093e\u091c \u092b\u093e\u0907\u0932'),  # RAM kitna
    ('volume_hindi', '\u0905\u0939\u093f\u0924\u093e\u0936\u093e \u092b\u093e\u0907\u0932'),  # volume badhao
]

print('=== Cue matching for Hindi requests (after fix) ===')
for name, req in hindi_requests:
    cues = _cues(req)
    # Find matched patterns
    matched = []
    for pattern_name, pattern in _CUES.items():
        if pattern.search(req):
            matched.append(pattern_name)
    print(f'{name}: matched={matched}, cues={cues}')
    print()
