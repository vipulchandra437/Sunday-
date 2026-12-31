#!/usr/bin/env python3
# Directly patch the semantic_validator.py file with the correct Devanagari pattern

# Read the file as bytes to preserve encoding
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    data = f.read()

# The old garbled pattern (English first, then Devanagari)
# We need to swap to Devanagari first
# 
# Key: the pattern is between '"apps": re.compile(\n        r"' and the closing '", re.I,'
# 
# Find the position of the apps pattern
marker = b'"apps": re.compile(\n        r"'
idx = data.find(marker)
if idx < 0:
    print('Marker not found')
else:
    print('Marker found at byte', idx)
    
    # Find the end of the pattern (before , re.I,)
    end_marker = b', re.I,'
    end_idx = data.find(end_marker, idx)
    if end_idx < 0:
        print('End marker not found')
    else:
        print('End marker found at byte', end_idx)
        
        # The pattern string is between the opening r" and the closing " before , re.I,
        # We need to replace just the pattern content
        
        # Extract the current pattern
        pattern_section = data[idx + len(marker):end_idx]
        print('Current pattern bytes (first 100):', pattern_section[:100])
        
        # The correct new pattern with Devanagari first
        # Devanagari: कैलकुलेटर|नोटपैड|ब्रेव
        # In UTF-8, these are specific byte sequences
        # Let me construct the new pattern
        
        # Actually, let me just replace the entire apps pattern section
        # with the corrected version
        
        # The new pattern string (Devanagari first):
        # r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"
        # But I need the exact UTF-8 bytes
        
        # From the binary analysis, the Devanagari bytes in the current pattern are:
        # bytes 31-77: Devanagari characters (0xe0 0xa4 ... pattern)
        # Let me construct the new pattern by replacing the Devanagari portion
        
        # Actually, I realize I should just use the edit tool approach but ensure 
        # the oldString matches exactly
        
        # Let me try a simpler approach: just replace the line that has the pattern
        # by finding the specific line and replacing it
        
        print('\nTrying line-based approach...')
        lines = data.decode('utf-8', errors='replace').split('\n')
        for i, line in enumerate(lines):
            if 'apps' in line.lower() and 're.compile' in line:
                print('Line %d:' % (i+1), line[:100])
                # The pattern is on the next line
                if i+1 < len(lines):
                    print('Line %d:' % (i+2), lines[i+1][:150])
                break
