#!/usr/bin/env python3
# Fix the _CUES dict structure

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# The _CUES dict should close with '}' after all entries
# Currently line 200 has ')' which is wrong - it should be '}' to close the dict
# But I need to make sure I'm replacing the right '}'

# Let me find the _CUES dict and ensure it closes properly
# The dict opening is at: _CUES: dict[str, re.Pattern[str]] = {
# It should close with: }  (possibly on its own line or after the last entry)

# Let me check what's around line 200
lines = content.split('\n')
for i in range(198, 202):
    if i < len(lines):
        print('Line %d:' % (i+1), lines[i][:100])

# The _CUES dict should end with '}' - let me find where and fix it
# Currently line 200 has ')' which needs to be '}'

# Replace the ')' on line 200 with '}'
# But I need to be careful - there might be other ')' that should stay

# Find all occurrences of ')' near line 200
for i in range(195, 205):
    if i < len(lines):
        line = lines[i]
        print('Line %d: %s' % (i+1, line.rstrip()[:50]))

# The simplest fix: replace the ')' on line 200 with '}'
# But I need to find the exact line

# Let me search for ')' that's at the end of the _CUES dict
# The _CUES dict should have its closing '}' after the last entry

# Check if line 200 just has ')' 
if lines[199].strip() == ')':
    # Replace it with '}'
    lines[199] = '}\n'
    print('Replaced line 200 with }')
else:
    print('Line 200 is not just '): %s' % lines[199].strip())

# Write the fixed content
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', errors='replace') as f:
    f.write(content)

print('Structure fix applied')
