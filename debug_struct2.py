#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    data = f.read()

# Find the English pattern
old_pat_bytes = b'(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'
idx = data.find(old_pat_bytes)
print('English pattern at byte', idx)

# Print bytes from the pattern start to 100 bytes after
snippet = data[idx:idx+100]
print('Bytes from pattern start:')
for i in range(min(80, len(snippet))):
    c = snippet[i]
    if 32 <= c < 127:
        print('  %d: %s' % (i, chr(c)), end=' ')
    else:
        print('  %d: 0x%02x' % (i, c), end=' ')
print()

# Now find where ", re.I," might be - search the whole file
idx2 = data.find(b', re.I,')
print('First ", re.I, in file at byte', idx2)

# And find all occurrences
all_occurrences = []
search_from = 0
while True:
    pos = data.find(b', re.I,', search_from)
    if pos < 0:
        break
    all_occurrences.append(pos)
    search_from = pos + 1
print('All ", re,I, occurrences:', all_occurrences)

# Check the one near the apps pattern
for occ in all_occurrences:
    if occ > 6872 and occ < 7200:  # Around the apps area
        print('Near apps area at byte', occ)
        # Print context
        snippet = data[occ-20:occ+20]
        for i in range(min(40, len(snippet))):
            c = snippet[i]
            if 32 <= c < 127:
                print('  %d: %s' % (i, chr(c)), end=' ')
            else:
                print('  %d: 0x%02x' % (i, c), end=' ')
        print()