#!/usr/bin/env python3
# Apply NEW-001 fix using binary mode to preserve Devanagari bytes

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    data = f.read()

# The old pattern string in bytes: r"(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"
# We need to find this and replace with Devanagari first

# The English pattern we know from earlier analysis starts at byte 31 after "apps": re.compile(\r\n        r"
# The pattern is: (?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])
# In the file, it appears as: (?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])

# Let me construct the old pattern bytes exactly
old_pat_bytes = b'(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'

# The Devanagari first: कैलकुलेटर|नोटपैड|ब्रेव in UTF-8
# From earlier analysis: b'\xe0\xa4\x95\xe0\xa4\xbf\xe0\xa4\xb8\xe0\xa4\x95\xe0\xa5\x8d\xe0\xa4\xaf\xe0\xa4\xbe|\xe0\xa4\xae\xe0\xa5\x87\xe0\xa4\x9f\xe0\xa4\xb0\xe0\xa4\xbe|\xe0\xa4\x95\xe0\xa4\xbe\xe0\xa4\xa8\xe0\xa4\xbe'
new_dev_bytes = b'\xe0\xa4\x95\xe0\xa4\xbf\xe0\xa4\xb8\xe0\xa4\x95\xe0\xa5\x8d\xe0\xa4\xaf\xe0\xa4\xbe|\xe0\xa4\xae\xe0\xa5\x87\xe0\xa4\x9f\xe0\xa4\xb0\xe0\xa4\xbe|\xe0\xa4\x95\xe0\xa4\xbe\xe0\xa4\xa8\xe0\xa4\xbe|'

# The full new pattern: Devanagari + | + English pattern
new_pat_bytes = new_dev_bytes + old_pat_bytes

# Find the old pattern in the data
idx = data.find(old_pat_bytes)
if idx >= 0:
    print('English pattern found at byte', idx)
    
    # Now find the surrounding "apps": re.compile section
    # We need to replace just the pattern string, from the opening r" to the closing "
    # Let me find where the pattern string starts (after r")
    pattern_start = data.find(b' r"', idx - 100)
    if pattern_start >= 0:
        # Find the end of the pattern (the closing " before , re.I,)
        pattern_end = data.find(b'", re.I,', pattern_start + 50)
        if pattern_end >= 0:
            print('Pattern section from', pattern_start, 'to', pattern_end)
            
            # Replace the pattern bytes within this section
            # The old pattern starts at the 'r"' position and goes to pattern_end
            # But we need to be careful - we're replacing just the content between r" and "
            
            # Actually, let me find the exact section: from the r" to the closing "
            # The section we want to replace is: r"(?<![A-Za-z])..."(for the English-only version)
            # We want to change it to: r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])...
            
            # Let me find where the r" starts
            r_quote = data.find(b' r"', pattern_start + 50)
            if r_quote >= 0:
                # The pattern content is between r" and the closing "
                # Find the closing " that ends the pattern
                # It should be followed by , re.I,
                close_quote = data.find(b'", re.I,', r_quote + 50)
                if close_quote >= 0:
                    # The old pattern content is between r_quote + 2 and close_quote
                    old_content = data[r_quote + 2:close_quote]
                    print('Old pattern content length:', len(old_content))
                    print('Old pattern content (first 50):', old_content[:50])
                    
                    # Replace just the pattern content
                    # New content: Devanagari + | + rest of old pattern (but old_pattern already includes the full alt)
                    # Actually, the new content should be: Devanagari|(?<![A-Za-z])...
                    # But old_content already has (?<![A-Za-z])... 
                    # So I just need to prepend the Devanagari + |
                    
                    new_content = new_pat_bytes  # This already includes the | and English pattern
                    
                    # Replace in the data
                    new_data = data[:r_quote + 2] + new_content + data[close_quote:]
                    
                    with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'wb') as f:
                        f.write(new_data)
                    print('Pattern replaced successfully in binary mode!')
                else:
                    print('Could not find closing quote')
            else:
                print('Could not find r"')
        else:
            print('Could not find pattern end')
    else:
        print('Could not find pattern start')
else:
    print('English pattern NOT found in data')
    # Debug: let me find the apps pattern marker
    idx2 = data.find(b'\"apps\": re.compile')
    if idx2 >= 0:
        print('apps marker at byte', idx2)
        snippet = data[idx2:idx2+100]
        for i in range(min(50, len(snippet))):
            c = snippet[i]
            if 32 <= c < 127:
                print('  %d: %s' % (i, chr(c)), end=' ')
            else:
                print('  %d: 0x%02x' % (i, c), end=' ')
        print()