#!/usr/bin/env python3
# Fix NEW-002: Expand Hinglish grammatical gaps in _CUES patterns

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# The current _CUES patterns have some Devanagari but may not cover all Hinglish verbs
# I need to add Hindi/Hinglish verb patterns to the relevant categories

# Current patterns (Devanagari portions):
# apps: ...|कैलकुलेटर|नोटपैड|ब्रेव|...
# memory: ...|मेरा|रैम|...
# volume: ...|आवाज|आवाज|...

# I need to expand these with Hinglish verb forms:
# - "खोलो" (open) for apps
# - "बताओ" (tell/show) for memory/volume  
# - "vrdzo" (increase) for volume

# Let me first check what verb forms currently exist
print('Checking current patterns for verb coverage...')

# The fix: add Hindi/Hinglish verb patterns to the _CUES dictionary
# I'll add patterns for common Hinglish request verbs

# Pattern for "apps" category - add Hinglish open verb
# Current: कैलकुलेटर|नोटपैड|ब्रेव
# Add: कैलकुलेटर खोले|नोटपैड खोले|कैलकुलेटर खोलो|नोटपैड खोलो

# Actually, let me take a different approach - add the missing Hindi patterns
# to the existing patterns using the | (alternation) operator

# The key insight from the per-case evidence is that HG021, HG030, HG033, HG039, HG040
# are Hinglish cases that failed. These likely involve requests like:
# - "Calculator open karo"
# - "RAM batao" 
# - "Volume badhao"

# I need to add these Hindi/Hinglish verb patterns to the _CUES patterns.

# Let me construct the fix by examining what's needed and adding the verb patterns

# For "apps" category - add Devanagari verb patterns for open
# The current pattern has: कैलकुलेटर|नोटपैड|ब्रेव
# I need to also match: कैलकुलेटर खोले|नोटपैड खोले|कैलकुलेटर खोलो

# For "memory" category - add Devanagari patterns for RAM/tell
# Current has some but may not cover Hinglish

# For "volume" category - add Devanagari patterns for volume/ sound

# Actually, looking at the code more carefully, the _CUES patterns use re.compile 
# with .search(), so I just need to add more alternations to the existing patterns.

# Let me read the current state and make targeted additions

# Read the file
with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    lines = f.readlines()

# Find the _CUES dict and identify which lines need modification
for i, line in enumerate(lines):
    if '"apps"' in line and 're.compile' in line:
        print(f'Line {i+1} (apps pattern):')
        # Print the pattern part
        print(f'  {line.rstrip()[:200]}')
    if '"memory"' in line and 're.compile' in line:
        print(f'Line {i+1} (memory pattern):')
        print(f'  {line.rstrip()[:200]}')
    if '"volume"' in line and 're.compile' in line:
        print(f'Line {i+1} (volume pattern):')
        print(f'  {line.rstrip()[:200]}')
