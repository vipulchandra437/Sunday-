#!/usr/bin/env python3
import re

# Read the file
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    lines = f.readlines()

# Find the "apps": re.compile line (line 195, 0-indexed: 194)
# And the pattern on the next line (line 196, 0-indexed: 195)
# We need to replace the pattern string

# Look for line 195-196 area
for i, line in enumerate(lines):
    if i >= 193 and i <= 197:
        # Print line info
        has_apps = 'apps' in line.lower()
        print('Line %d: %s' % (i+1, line.rstrip()[:100]))

# Now find and replace the pattern
# The pattern is on line 196 (0-indexed 195), starting after "re.compile("
# Let me find the exact line and replace it

for i in range(193, min(198, len(lines))):
    line = lines[i]
    if 'apps' in line.lower() and 're.compile' in line:
        print('\nFound apps pattern at line', i+1)
        # This line is: "    "apps": re.compile(
        # The pattern string is on the next line(s)
        # Let me look at lines i+1 to i+3
        for j in range(i+1, min(i+4, len(lines))):
            print('Line %d:' % (j+1), lines[j][:150])
