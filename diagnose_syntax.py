#!/usr/bin/env python3
# Diagnose the syntax error in semantic_validator.py

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    lines = f.readlines()

# Look at lines 186-200 which should contain the _CUES dict and apps pattern
for i in range(185, 200):
    if i < len(lines):
        line = lines[i]
        # Try to encode as ASCII safely
        try:
            safe = line.encode('ascii', errors='replace').decode('ascii')
        except:
            safe = '<<error>>'
        print('Line %d:' % (i+1), safe[:150])
