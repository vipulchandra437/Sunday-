#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    lines = f.readlines()

# Print lines 193-197 with encoding guard
output_lines = []
for i in range(192, min(198, len(lines))):
    line = lines[i]
    # Encode safely
    try:
        safe = line[:80].encode('ascii', errors='replace').decode('ascii')
    except:
        safe = '<<encoding error>>'
    output_lines.append('Line %d (len=%d): %s' % (i+1, len(line), safe))

with open(r'D:\Project Work\sunday\output2.txt', 'w', errors='replace') as f:
    f.write('\n'.join(output_lines))
print('Written to output2.txt')
