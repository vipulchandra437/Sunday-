#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    lines = f.readlines()

# Print lines 193-197
for i in range(192, min(198, len(lines))):
    line = lines[i]
    print('Line %d (len=%d): %s' % (i+1, len(line), line[:80]))
