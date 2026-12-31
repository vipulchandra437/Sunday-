#!/usr/bin/env python3
# Fix the volume pattern in _CUES dict using text-based replacement

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The volume _CUES entry - find it and replace the pattern
# From the context, the pattern is somewhere in the _CUES dict
# Let me search for the specific pattern text

# The pattern in the _CUES dict has: (?<![A-Za-z])volume(?![A-Za-z])|corrupted_devanagari
# I need to replace the corrupted Devanagari with proper Hindi

# Search for the volume pattern context
old = '|�+��_�o��|'
# Actually, let me find the exact text to replace
idx = content.find('|�+��_�o��')
if idx >= 0:
    print('Found corrupted Devanagari at', idx)
    # Print context
    start = max(0, idx - 50)
    end = min(len(content), idx + 100)
    print('Context:', repr(content[start:end]))
else:
    print('Corrupted Devanagari not found')
    # The pattern might have different bytes. Let me search for the volume _CUES entry
    idx2 = content.find('"volume"')
    if idx2 >= 0:
        print('"volume" found at', idx2)
        # Print 200 chars around it
        snippet = content[idx2-50:idx2+200]
        # Keep only ASCII-safe chars
        safe = ''
        for c in snippet:
            try:
                c.encode('ascii')
                safe += c
            except:
                safe += '?'
        print('ASCII-safe context:', repr(safe[:100]))