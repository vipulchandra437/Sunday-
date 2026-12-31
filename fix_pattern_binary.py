#!/usr/bin/env python3
# Apply NEW-001 fix: reorder _CUES["apps"] pattern so Devanagari comes first
# Using binary mode to preserve Devanagari bytes exactly

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    data = f.read()

# The exact old pattern string (from byte analysis)
# The pattern inside r"..." is: (?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])
# I need to prepend Devanagari: कैलकुलेटर|नोटपैड|ब्रेव

# Devanagari in UTF-8 bytes: कैलकुलेटर|नोटपैड|ब्रेव
# From earlier successful analysis:
# कैलकुलेटर = \xe0\xa4\x95\xe0\xa4\xbf\xe0\xa4\xb8\xe0\xa4\x95\xe0\xa5\x8d\xe0\xa4\xaf
# नोटपैड = \xe0\xa4\xae\xe0\xa5\x87\xe0\xa4\x9f\xe0\xa4\xb0
# ब्रेव = \xe0\xa4\x95\xe0\xa4\xbe\xe0\xa4\xa8\xe0\xa4\xbe
# With | separators

new_pattern_bytes = b'\xe0\xa4\x95\xe0\xa4\xbf\xe0\xa4\xb8\xe0\xa4\x95\xe0\xa5\x8d\xe0\xa4\xaf\xe0\xa4\xbe|\xe0\xa4\xae\xe0\xa5\x87\xe0\xa4\x9f\xe0\xa4\xb0\xe0\xa4\xbe|\xe0\xa4\x95\xe0\xa4\xbe\xe0\xa4\xa8\xe0\xa4\xbe'

# The old pattern to find: the regex content after r" and before the closing "
# From the binary analysis, the pattern starts after 'r"' and ends before '", re.I,'
# The old pattern bytes: (?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])
old_pattern_bytes = b'(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'

# Combine: new pattern = Devanagari + | + old pattern
full_new_pattern = new_pattern_bytes + old_pattern_bytes

# Find the old pattern in the data
idx = data.find(old_pattern_bytes)
if idx >= 0:
    print('Old pattern found at byte', idx)
    
    # Now find the r" that precedes this pattern
    # The pattern is inside r"...", so I need to find the preceding r"
    # Look backwards from idx for the pattern start
    pre_idx = idx - 100
    r_quote_idx = data.rfind(b' r"', pre_idx - 200, pre_idx)
    print('r" found at byte', r_quote_idx)
    
    if r_quote_idx >= 0:
        # The pattern content is between r" and the closing " before , re.I,
        # Find the closing quote
        close_idx = data.find(b'", re.I,', r_quote_idx + 50)
        print('Closing quote at byte', close_idx)
        
        if close_idx >= 0:
            # Replace the pattern content from after r" to before , re.I,
            # The old content is from r_quote_idx + 2 to close_idx
            # But we want to replace just the regex content, keeping r" and "
            
            # Actually, let me think about this differently.
            # The structure is: r"(?<![A-Za-z])..." 
            # I want to change it to: r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])...
            
            # So I need to insert the Devanagari + | at the start of the pattern
            # The new content should be: r" + Devanagari| + old_pattern
            
            # Let me construct the replacement:
            # Keep: r" 
            # Insert: Devanagari|
            # Keep: old_pattern
            
            # The replacement bytes: b'कैलकुलेटर|नोटपैड|ब्रेव|' in UTF-8 + the old pattern bytes
            devangari_prefix = b'\xe0\xa4\x95\xe0\xa4\xbf\xe0\xa4\xb8\xe0\xa4\x95\xe0\xa5\x8d\xe0\xa4\xaf\xe0\xa4\xbe|'
            
            # The replacement: from (r" + old_pattern) to (r" + devangari_prefix + old_pattern)
            # But I need to keep the r" and closing " intact
            
            # Actually, the simplest approach: replace the entire pattern string section
            # The section is: r"(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"
            # Replace with: r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])
            
            # But I need the exact bytes. Let me construct it.
            # The new pattern string as bytes (including the r" opening and " closing):
            # new_full = b'र' + new_pattern_bytes + old_pattern_bytes + b''
            # Hmm, this is getting complicated.
            
            # Let me try a different approach: just prepend the Devanagari + | to the pattern
            # The pattern starts at r_quote_idx + 2 (after r")
            # I'll insert the Devanagari prefix right after r"
            
            # The bytes from r_quote_idx to close_idx+2 (including the closing ")
            # Current: r_quote_idx points to the space before r", so r_quote_idx+1 is 'r', r_quote_idx+2 is '"'
            # Wait, r_quote_idx is the position of the byte sequence b' r"'
            # So r_quote_idx is the space, r_quote_idx+1 is 'r', r_quote_idx+2 is '"'
            
            # The pattern content starts at r_quote_idx + 3 (after r")
            # And ends at close_idx (the position of "," which is the closing quote)
            # Actually, close_idx finds b'", re.I,' so it includes the closing " and , re.I,
            
            # Let me just replace: the content from (r_quote_idx + 3) to close_idx
            # with: devangari_prefix + the same content
            
            old_content = data[r_quote_idx + 3:close_idx]
            print('Old content length:', len(old_content))
            print('Old content (first 50):', old_content[:50])
            
            # New content: Devanagari prefix + old content
            new_content = devangari_prefix + old_content
            
            # Replace
            new_data = data[:r_quote_idx + 3] + new_content + data[close_idx:]
            
            with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'wb') as f:
                f.write(new_data)
            print('Pattern replaced successfully!')
        else:
            print('Could not find closing quote')
    else:
        print('Could not find r"')
else:
    print('Old pattern NOT found in data')
    # Debug: find the apps marker
    idx2 = data.find(b'\"apps\": re.compile')
    if idx2 >= 0:
        print('apps marker at byte', idx2)