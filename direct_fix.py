#!/usr/bin/env python3
# Directly fix the "apps" pattern in semantic_validator.py
# Replace the garbled pattern with the correct one that has Devanagari first

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    content = f.read()

# Find the "apps": re.compile section and replace the pattern
# The pattern is on line 196, inside the raw string
# Current garbled pattern area - find and replace

# Search for the specific byte sequence that identifies the apps pattern
# We'll replace the entire pattern string

# The correct new pattern (Devanagari first):
# r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"
new_pattern = r'कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'

# Find the old pattern - look for the byte sequence that identifies it
# From the binary analysis, the pattern area starts after '"apps": re.compile(\n        r"'
old_mark = b'"apps": re.compile(\n        r"'
idx = content.find(old_mark)
if idx >= 0:
    # The pattern extends for about 130 bytes from this point
    # Replace from the start of the pattern string to the closing quote+comma
    # Find the end of the pattern (before the re.I flag)
    end_idx = content.find(b'", re.I,', idx + 200)
    if end_idx >= 0:
        print('Found pattern area at byte', idx)
        print('Old pattern length: ', end_idx - idx + len(b', re.I,'))
        
        # Replace the pattern
        new_content = content[:idx] + new_pattern.encode('utf-8') + content[end_idx:]
        with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'wb') as f:
            f.write(new_content)
        print('Pattern replaced successfully - Devanagari alternatives now first')
    else:
        print('Could not find end of pattern')
else:
    print('Could not find the apps pattern marker')
