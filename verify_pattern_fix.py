#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# Check if the apps pattern has Devanagari first
# Look for the pattern: Devanagari + | + English word-boundary
dev_pattern = '\u0915\u093f\u0938\u0915\u094d\u092f\u093e|\u092e\u0947\u091f\u0930\u093e|\u0915\u093e\u0928\u093e'
english_pattern = '(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'

if dev_pattern in content:
    print('Devanagari pattern found (first)')
elif english_pattern.split('|')[0] in content:
    print('English pattern found (first)')
else:
    print('Neither pattern found clearly')

# Check if the new pattern structure is present
# The new pattern should have Devanagari before the English part
if 'कैलकुलेटर|नोटपैड|ब्रेव' in content:
    print('Devanagari text कैलकुलेटर|नोटपैड|ब्रेव found in file')
else:
    print('Devanagari text not found in file')

# Check for the old pattern order
if '(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])|कैलकुलेटर|नोटपैड|ब्रेव' in content:
    print('Old pattern order (English first) still present')
else:
    print('Old pattern order not found (good - reordering succeeded)')
