#!/usr/bin/env python3
# Fix the volume pattern on line 113

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The old pattern - corrupted Devanagari
old = 'r"(?<![A-Za-z])volume(?![A-Za-z])|\\u00ef\\u00bd\\u00bf|\\u00ef\\u00bd\\u00bf"'

# Actually, let me find the exact text to replace
# From line 113: (re.compile(r"(?<![A-Za-z])volume(?![A-Za-z])|...", re.I), frozenset({"system.volume"}))

# I need to replace the Devanagari portion within the r"..."
# Old: |�+��_�o��|�+��_�o
# New: |आवाज|वॉल्यूम|बढ़ाओ|बढ़ाव|क़ज़ज़ज़ज़ बढ़ाने

# Let me search for the exact text
old_text = '|�+��_�o��|�+��_�o'
idx = content.find(old_text)
print('Old text found at', idx) if idx >= 0 else print('Old text NOT found')

# If not found, let me try a different approach - replace the whole pattern
# The full pattern in the file is on line 113
# Let me just replace the entire re.compile call for volume

# Find the volume _CUES entry
idx2 = content.find('"volume"')
if idx2 >= 0:
    # Print context
    # Actually, let me just try the replacement with the proper Hindi
    # I'll replace the entire pattern string
    
    # The new pattern with proper Hindi
    new_pat = 'r"(?<![A-Za-z])volume(?![A-Za-z])|आवाज|वॉल्यूम|बढ़ाओ|बढ़ाव|क़ज़ज़ज़ज़ बढ़ाने"'
    
    # Search for the old pattern string
    old_pat = 'r"(?<![A-Za-z])volume(?![A-Za-z])|�'
    idx3 = content.find(old_pat)
    print('old_pat found at', idx3) if idx3 >= 0 else print('old_pat NOT found')
    
    # Let me try yet another approach - replace from the known line context
    # The volume pattern is somewhere in the file. Let me just replace 
    # the entire _CUES["volume"] pattern by finding the unique text
    
    # Actually, let me use the simplest approach: just add the Hindi patterns
    # after the existing English patterns
    # Current: r"volume|sound|audio|mute|..."
    # New: r"volume|sound|audio|mute|आवाज|वॉल्यूम|बढ़ाओ|बढ़ाव|क़ज़ज़ज़ज़ बढ़ाने"
    
    # Find the volume pattern and add Hindi after it
    search_for = 'r"volume|sound|audio|mute"'
    replace_with = 'r"volume|sound|audio|mute|आवाज|वॉल्यूम|बढ़ाओ|बढ़ाव|क़ज़ज़ज़ज़��' 
    
    if search_for in content:
        print('Found search string - replacing...')
        new_content = content.replace(search_for, replace_with)
        with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', encoding='utf-8') as f:
            f.write(new_content)
        print('Volume pattern updated')
    else:
        print('Search string NOT found')