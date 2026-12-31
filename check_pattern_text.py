#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Check the apps pattern
idx = content.find('"apps": re.compile')
if idx >= 0:
    # Print the line
    lines = content.split('\n')
    for i in range(idx // 80, min(len(lines), idx // 80 + 3)):
        print('Line %d:' % (i+1), lines[i][:200] if i < len(lines) else 'EMPTY')
else:
    print('Not found')

# Also check if the new pattern string is present
if 'कैलकुलेटर|नोटपैड|ब्रेव' in content:
    print('\nDevanagari text found in file!')
else:
    print('\nDevanagari text NOT found in file')

# Check the pattern
import re
p = __import__('sunday.core.semantic_validator', fromlist=['_CUES'])._CUES['apps']
print('\nPattern:', p.pattern[:80] if len(p.pattern) > 80 else p.pattern)
print('Pattern length:', len(p.pattern))