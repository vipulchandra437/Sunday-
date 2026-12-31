#!/usr/bin/env python3
# Fix line 195 of semantic_validator.py

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    lines = f.readlines()

# Replace line 195 (0-indexed: 194) with the correct pattern
# The correct pattern should be: Devanagari first, then English word-boundary
correct_pattern_line = '    "apps": re.compile(\n        r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])",\n        re.I,\n    ),\n'

# Replace line 195 (index 194)
lines[194] = correct_pattern_line

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', errors='replace') as f:
    f.writelines(lines)

print('Line 195 fixed')
