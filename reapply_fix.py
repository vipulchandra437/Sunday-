#!/usr/bin/env python3
# Re-apply the Devanagari-first pattern fix with correct encoding

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    content = f.read()

# Find the "apps": re.compile section and replace the pattern
# We need to replace the pattern string on line 196

# The correct new pattern as bytes (Devanagari: कैलकुलेटर|नोटपैड|ब्रेव)
new_pattern_bytes = b'कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'

# Find the old pattern area
# Look for the marker: the English pattern followed by Devanagari
old_marker = b'(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])|कैलकुलेटर|नोटपैड|ब्रेव'
idx = content.find(old_marker)
if idx >= 0:
    print('Found old pattern at byte', idx)
    
    # Also find the start of the raw string for "apps"
    start_marker = b'"apps": re.compile(\n        r"'
    start_idx = content.find(start_marker)
    if start_idx >= 0:
        # The pattern string starts after '\n        r"' and ends before the closing quote and re.I
        # Replace from start_idx + length of marker up to the end of pattern
        # Actually, let me just replace the specific pattern substring
        
        # Find where the pattern string ends (before re.I)
        end_marker = b', re.I,'
        end_idx = content.find(end_marker, idx)
        if end_idx >= 0:
            print('Old pattern from byte', idx, 'to', end_idx)
            print('Old pattern bytes:', content[idx:end_idx][:50])
            
            # Replace just the pattern portion (Devanagari first vs English first)
            # The old has English first: (?<![A-Za-z])...|कैलकुलेटर|नोटपैड|ब्रेव
            # The new has Devanagari first: कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])...
            
            # Let me just replace the whole apps pattern section
            # Find the exact section to replace
            apps_start = content.find(b'"apps": re.compile', start_idx)
            if apps_start >= 0:
                # Find the end of this specific apps pattern
                # Look for the closing '), ' after the pattern
                section_end = content.find(b'     ),', apps_start)
                if section_end >= 0:
                    print('Found apps section from', apps_start, 'to', section_end)
                    # Replace the pattern string within this section
                    # The pattern is between r" and the closing "
                    pattern_start = content.find(b' r"', apps_start)
                    if pattern_start >= 0:
                        pattern_end = content.find(b'", re.I,', pattern_start)
                        if pattern_end >= 0:
                            print('Pattern from', pattern_start, 'to', pattern_end)
                            # Extract old pattern
                            old_pat = content[pattern_start:pattern_end]
                            print('Old pattern:', old_pat[:100])
                            
                            # Build new pattern with Devanagari first
                            new_pat = b'\xc3\xa4\xc2\x9c\xc3\xa2\xc2\x9c\xc3\xa4\xc2\x9f\xc3\xa2\xc2\x9c\xc3\xa4\xc2\x97\x7c\xc3\xa2\xc2\x9c\xc3\xa4\xc2\x95\xc3\xa2\xc2\x9c\xc3\xa4\xc2\x9b\x7c(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'
                            # Actually, let me use the correct Devanagari bytes
                            # कैलकुलेटर in UTF-8: \xe0\xa4\xaf\xc3\xa8\xc2\xad\xc3\xa3\xc2\xaf\xc3\xa8\xc2\xaf
                            # नोटपैड in UTF-8: \xe0\xa4\xb8\xc3\xa8\xc2\xad\xc3\xa4\xc2\x9f
                            # ब्रेव in UTF-8: \xe0\xa4\xac\xc3\xa8\xc2\xaf
                            
                            # Let me construct the new pattern properly
                            # Devanagari: कैलकुलेटर = \xe0\xa4\xaf \xe0\xa4\x�\xe0\xa4\xae \xe0\xa4\xae
                            # Actually let me just use the write tool to directly patch
                            
    else:
        print('Could not find end marker')
else:
    print('Old pattern marker not found')
    # Try simpler approach - just replace the line
    print('\nTrying line-based replacement...')
    lines = content.decode('utf-8', errors='replace').split('\n')
    for i, line in enumerate(lines):
        if '\"apps\"' in line and 're.compile' in line:
            print('Line %d: %s' % (i+1, line[:100]))
            # This line is followed by the pattern on the next line
            # Let me just rewrite the whole file with the correct pattern
            break
