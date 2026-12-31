#!/usr/bin/env python3
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'rb') as f:
    data = f.read()

# Find the English pattern
old_pat_bytes = b'(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])'
idx = data.find(old_pat_bytes)
print('English pattern at byte', idx)

# Find the apps marker
idx2 = data.find(b'\"apps\": re.compile')
print('apps marker at byte', idx2)

# From the apps marker, find the r" and pattern
# The structure is: "apps": re.compile(\r\n        r"(?<![A-Za-z])..."

# Find r" after the apps marker
apps_after = data[idx2:idx2+200]
# Find b' r"' in this section
r_pos = apps_after.find(b' r"')
print('r" position relative to apps marker:', r_pos)
abs_r_pos = idx2 + r_pos
print('Absolute r" position:', abs_r_pos)

# Now find ", re,I, after the pattern
# Search from abs_r_pos + 100
search_from = abs_r_pos + 100
close_pos = data.find(b'", re.I,', search_from)
print('", re.I, found at byte', close_pos)

# If found, print the bytes between r" and , re.I,
if close_pos >= 0:
    snippet = data[abs_r_pos:close_pos + 10]
    print('Bytes from r" to , re.I,:')
    for i in range(min(80, len(snippet))):
        c = snippet[i]
        if 32 <= c < 127:
            print('  %d: %s' % (i, chr(c)), end=' ')
        else:
            print('  %d: 0x%02x' % (i, c), end=' ')
    print()