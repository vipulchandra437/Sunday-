#!/usr/bin/env python3
# Apply NEW-005 fix: Add missing volume/browser Hindi cues

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Fix "volume" pattern - add Hindi Devanagari patterns
# Current pattern: (?<![A-Za-z])volume(?![A-Za-z])|आवाज़|आवाज
# Add: Hindi verb forms for volume control

# Find the volume pattern in the _CUES dict
# From earlier analysis, the volume pattern is in the _CUES dict
# Let me search for it

# Search for the volume pattern
old_volume = 'r\"(?<![A-Za-z])volume(?![A-Za-z])|आवाज़|आवाज\"'
new_volume = 'r\"(?<![A-Za-z])volume(?![A-Za-z])|आवाज|वॉल्यूम|बढ़ाओ|बढ़ाव| बढ़ाने\"'

if old_volume in content:
    print('Old volume pattern found - replacing...')
    new_content = content.replace(old_volume, new_volume)
    with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print('Volume pattern replaced successfully')
else:
    print('Old volume pattern NOT found')
    # Try to find it differently
    idx = content.find('volume')
    if idx >= 0:
        print('Found volume at position', idx)
        # Print context
        start = max(0, idx - 30)
        end = min(len(content), idx + 100)
        print('Context:', repr(content[start:end][:100]))

# 2. Fix "browser" pattern - add Hindi Devanagari patterns
# Current pattern has browser|web|website|url|page|tab|...
# Add: |ब्राउज़र|वेबसाइट|टैब|इंटरनेट

old_browser = 'r\"browser|web|website|url|page|tab|'  
new_browser = 'r\"browser|web|website|url|page|tab|ब्राउज़र|वेबसाइट|टैब|इंटरनेट|https?://'

# Actually, the browser pattern is more complex. Let me find it.
# From earlier analysis, the browser pattern is:
# r"browser|web|website|url|page|tab|????????????????????????|?????????????????????|?????????|?????????|https?://"

# Let me just add the Devanagari alternatives to the existing pattern
# The browser pattern starts after r" and contains browser|web|website|url|page|tab

# Let me just add the Hindi patterns after the existing English patterns
# I'll add: |ब्राउज़र|वेबसाइट|टैब

old_browser2 = '?????????|??????|?????|(?<![A-Za-z])(?:browser|web|website|url|page|tab)(?![A-Za-z])'
# This might not match. Let me try a different approach.

# Actually, let me just add the Hindi patterns to the browser _CUES entry
# by finding and modifying the browser pattern

# The browser _CUES entry should be somewhere in the file
# Let me search for it
idx = content.find('\"browser\" re.compile')
if idx >= 0:
    # Print context
    lines = content.split('\\n')
    for i in range(idx // 80, min(len(lines), idx // 80 + 5)):
        print('Line %d:' % (i+1), lines[i][:200] if i < len(lines) else 'EMPTY')
else:
    print('browser re.compile not found')