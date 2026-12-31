import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import _cues, _is_unsupported_request

# Test Hindi deterministic routing - do these cues match?
# Use explicit byte strings to avoid encoding issues
hindi_requests = [
    b'\u092e\u0947\u091f\u0930\u093e \u0915\u093f\u0928\u093e',       # Open Notepad (Hindi): "notepad kholo"
    r'\u0915\u093f\u0938\u0915\u094d\u092f\u093e \u0915\u093f\u0938\u0915\u094d\u092f\u093e',   # Open Calculator (Hinglish/Hindi)
    r'\u0930\u093e\u091c \u092b\u093e\u0907\u0932',          # How much RAM (Hinglish)
    r'\u0905\u0939\u093f\u0924\u093e\u0936\u093e \u092b\u093e\u0907\u0932',  # Increase volume (Hindi)
]

print('=== Cue matching for Hindi requests ===')
for i, req in enumerate(hindi_requests):
    req_str = req.decode('utf-8') if isinstance(req, bytes) else req
    cues = _cues(req_str)
    print('Request %d:' % (i+1), req_str)
    print('  Cues: ', end='')
    for k, v in cues.items():
        if v:
            print(k, end=' ')
    print()
    try:
        unsupported = _is_unsupported_request(req_str)
    except Exception as e:
        unsupported = 'ERROR: ' + str(e)
    print('  unsupported:', unsupported)
    print()
