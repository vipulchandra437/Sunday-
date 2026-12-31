#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    lines = f.readlines()

# Print lines 194-198
for i in range(193, min(198, len(lines))):
    line = lines[i]
    try:
        encoded = line.encode('ascii', errors='replace').decode('ascii')
    except:
        encoded = '<<error>>'
    print('Line %d:' % (i+1), encoded[:100])
