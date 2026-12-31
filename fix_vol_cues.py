#!/usr/bin/env python3
# Fix NEW-005: Add missing volume Hindi cues to _CUES dict

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The volume _CUES entry - find it and replace the pattern
# Current: "volume": re.compile(r"volume|sound|audio|mute|...corrupted devanagari...", re.I)
# Target: "volume": re.compile(r"volume|sound|audio|mute|आवाज|वॉल्यूम|बढ़ाओ|बढ़ाव|क़ज़ज़ज़ बढ़ाने", re.I)

# Find the volume pattern and replace the Devanagari portion
# The pattern is: r"volume|sound|audio|mute|...|", re.I)

# Let me search for the exact old pattern and replace it
# I'll search for the volume _CUES entry and replace the pattern string

# Search for the volume pattern start
old = 'r"volume|sound|audio|mite|'
# Hmm, let me find the actual pattern text

# From the cues_section.txt, the volume pattern starts with:
# r"volume|sound|audio|mute|

# Let me search for a distinctive part
idx = content.find('r"volume|sound|audio|mute')
if idx >= 0:
    print('Found volume pattern at', idx)
    # Print surrounding context
    # The pattern continues for about 100 chars
    snippet = content[idx:idx+150]
    # Keep only printable ASCII
    printable = ''.join(c for c in snippet if 32 <= ord(c) < 127)
    print('Printable snippet:', printable[:100])
else:
    print('Volume pattern not found with that search')
    # Try finding the volume _CUES entry
    idx2 = content.find('"volume"')
    if idx2 >= 0:
        print('"volume" found at', idx2)
        # Print 300 chars around it
        snippet2 = content[max(0, idx2-50):idx2+300]
        # Keep only printable
        printable2 = ''.join(c for c in snippet2 if 32 <= ord(c) < 127)
        print('ASCII-safe snippet:', printable2[:100])