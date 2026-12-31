#!/usr/bin/env python3
# Reorder the _CUES["apps"] pattern so Devanagari comes first

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    data = f.read()

# Find the "apps": re.compile section
# The pattern is: r"(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])|कैलकुलेटर|नोटपैड|ब्रेव"
# We need: r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"

# Search for the specific byte sequence that identifies the current pattern order
# Look for the English pattern part followed by Devanagari
english_first = b'(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])|'
# Devanagari in UTF-8: कैलकुलेटर = \xe0\xa4\xaf \xe0\xa4\xbe\xe0\xa4\xa8 \xe0\xa4\xae
# नोटपैड = \xe0\xa4\xb8 \xe0\xa4\xbe\xe0\xa4\xa8\xe0\xa4\xa0\xe0\xa5\x00
# ब्रेव = \xe0\xa4\xac \xe0\xa4\xbe\xe0\xa4\xa8\xe0\xa4\xb0

# Actually, let me search for the pattern using the known structure
# The current pattern has the English part first

# Let me search for "(?<![A-Za-z])(?:apps?" in the data
idx = data.find(b'(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])')
if idx >= 0:
    print('English pattern found at byte', idx)
    
    # Now find the Devanagari part after it
    # The Devanagari starts after the | following the English pattern
    dev_start = data.find(b'|', idx + 50)
    if dev_start >= 0:
        # Find the end of the Devanagari part
        dev_end = data.find(b'|', dev_start + 1)
        if dev_end >= 0:
            print('Devanagari part from', dev_start, 'to', dev_end)
            dev_part = data[dev_start+1:dev_end]
            print('Devanagari bytes:', dev_part[:50])
            
            # Now swap the order: put Devanagari first
            # New pattern: Devanagari + | + English
            # But I need the full Devanagari string
            
            # Let me just replace the entire apps pattern section
            # Find the start of the apps pattern (the "apps": re.compile part)
            apps_start = data.find(b'"apps": re.compile', idx - 100)
            if apps_start >= 0:
                # Find the end of this apps pattern (the '), ' after re.I)
                apps_end = data.find(b'     ),', apps_start)
                if apps_end >= 0:
                    print('Apps section from', apps_start, 'to', apps_end)
                    
                    # Get the full current pattern
                    current_pattern = data[apps_start:apps_end]
                    print('Current pattern length:', len(current_pattern))
                    
                    # Construct the new pattern with Devanagari first
                    # I need the exact Devanagari text
                    # From the earlier analysis, the Devanagari is: कैलकुलेटर|नोटपैड|ब्रेव
                    # In UTF-8 bytes:
                    devanagari = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e|\u092e\u0947\u091f\u0930\u093e|\u0915\u093e\u0928\u093e'
                    
                    # The new pattern string
                    new_pattern_str = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e|\u092e\u0947\u091f\u0930\u093e|\u0915\u093e\u0928\u093e|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'
                    
                    # Encode it to UTF-8
                    new_pattern_bytes = new_pattern_str.encode('utf-8')
                    print('New pattern bytes length:', len(new_pattern_bytes))
                    print('New pattern (first 50):', new_pattern_bytes[:50])
                    
                    # Replace the pattern section
                    new_data = data[:apps_start] + new_pattern_bytes + data[apps_end:]
                    
                    with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'wb') as f:
                        f.write(new_data)
                    print('Pattern reordered successfully!')
                    
                    # Verify the change
                    with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
                        lines = f.readlines()
                    for i in range(193, 198):
                        print('Line %d:' % (i+1), lines[i][:100])
                else:
                    print('Could not find end of apps section')
            else:
                print('Could not find start of apps section')
        else:
            print('Could not find end of Devanagari part')
    else:
        print('Could not find Devanagari part start')
else:
    print('English pattern not found')
