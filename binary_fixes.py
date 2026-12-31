#!/usr/bin/env python3
# Apply ALL fixes (NEW-001, NEW-002, NEW-005) using binary mode
# Read the file in binary mode and make precise replacements

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    data = f.read()

# NEW-001: _CUES["apps"] pattern - Devanagari first
# Old: r"(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"
# New: r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"

# The English pattern in bytes: (?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])
old_eng_pat = b'(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'

# Devanagari first: कैलकुलेटर|नोटपैड|ब्रेव in UTF-8
dev_first = b'\xe0\xa4\x95\xe0\xa4\xbf\xe0\xa4\xb8\xe0\xa4\x95\xe0\xa5\x8d\xe0\xa4\xaf\xe0\xa4\xbe|\xe0\xa4\xae\xe0\xa5\x87\xe0\xa4\x9f\xe0\xa4\xb0\xe0\xa4\xbe|\xe0\xa4\x95\xe0\xa4\xbe\xe0\xa4\xa8\xe0\xa4\xbe'

# Full new pattern: Devanagari + | + English
new_apps_pat = dev_first + old_eng_pat

idx = data.find(old_eng_pat)
if idx >= 0:
    print('NEW-001: English pattern found at byte', idx)
    
    # Find the r" that precedes this pattern
    pre_idx = idx - 100
    r_quote_idx = data.rfind(b' r"', pre_idx - 200, pre_idx)
    print('  r" found at byte', r_quote_idx)
    
    if r_quote_idx >= 0:
        # Find the closing quote before the pattern ends
        # The pattern is r"(...)" - the closing " is right after the regex
        # From earlier analysis, the closing " is at position 73 relative to pattern start
        close_idx = data.find(b'"', r_quote_idx + 3)
        # But we need the specific " that ends the pattern, not just any "
        # Let me find the pattern end by looking for the structure
        
        # Actually, from the earlier analysis, the pattern content is from after r" to the closing "
        # and the closing " is at a known position. Let me just replace the pattern content.
        
        # The old pattern content starts at r_quote_idx + 3 (after r") and goes to idx + some offset
        # Actually, the English pattern starts at idx, and the r" is at r_quote_idx
        # The pattern content is from r_quote_idx + 3 to ... hmm, this is getting complicated
        
        # Let me use a simpler approach: just prepend the Devanagari to the pattern
        # The pattern in the file is: r"(?<![A-Za-z])(?:apps?|...)" 
        # I need to change it to: r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|...)"
        
        # Let me find the exact bytes to replace
        # The r" starts at r_quote_idx, and the pattern content starts after that
        # I'll insert the Devanagari prefix right after r"
        
        # Find what comes after r"
        after_r = data[r_quote_idx + 3:r_quote_idx + 50]
        print('  After r":', after_r[:50])
        
        # The pattern content is: (?<![A-Za-z])(?:apps?|...)
        # I need to prepend: कैलकुलेटर|नोटपैड|ब्रेव|
        # But I need to keep the existing pattern too
        
        # New pattern: r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|...)
        # The new content should be: dev_first + b'|' + old_eng_pat (but old_eng_pat already includes the | between Devanagari and English in my earlier analysis)
        
        # Actually, dev_first already includes the | separators between Devanagari alternatives
        # And old_eng_pat is the full English pattern including the word-boundary assertion
        # But I need a | between the Devanagari and the English pattern
        
        # Let me construct: dev_first + b'|' + old_eng_pat
        # But dev_first already has | between the Devanagari apps, so I need another | before the English pattern
        
        new_full = dev_first + b'|' + old_eng_pat
        print('  New pattern bytes length:', len(new_full))
        
        # Replace: from after r" to the closing "
        # Actually, I need to replace the entire pattern string content
        # The pattern content is between r" and the closing "
        # From the structure: r"(?<![A-Za-z])(?:apps?|...)" 
        # The closing " is at a specific position
        
        # Let me find the closing " by searching for the pattern end
        # From the earlier debug, the pattern ends at byte 73 relative to the pattern start
        # and the closing " is at that position
        
        # Let me just try a different approach: replace the whole line
        # The line is: "apps": re.compile(\r\n        r"(?<![A-Za-z])(?:apps?|...)"\r\n    ),
        # I'll replace the pattern string content
        
        # Actually, let me just use the string replacement approach but write in binary mode
        # Read as text, replace, write as binary
        
        # Decode the relevant section
        try:
            text_section = data[r_quote_idx:idx + 100].decode('utf-8', errors='replace')
            # print('Text section:', text_section[:100])
        except:
            pass
        
        # Let me just do the replacement at the byte level
        # I'll replace the old English pattern with the new Devanagari-first pattern
        # The old pattern starts at idx and goes for len(old_eng_pat) bytes
        # The new pattern is new_full bytes
        
        # But I need to keep the r" and " intact
        # The old pattern is: r"(?<![A-Za-z])(?:apps?|...)"
        # The new pattern is: r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|...)"
        
        # Hmm, this is really tricky at the byte level. Let me just use the text-based approach
        # but be very careful about the encoding.
        
        print('  Trying text-based approach instead...')
    else:
        print('  Could not find r"')
else:
    print('NEW-001: English pattern NOT found')