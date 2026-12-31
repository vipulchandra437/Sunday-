#!/usr/bin/env python3
# Apply NEW-002 fix: Add Hinglish target questions for missing categories

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the _TARGET_QUESTIONS dict and add missing entries
# Current entries include: note (en/hi/hinglish), file (en/hi/hinglish), app (en/hi/hinglish)
# I need to add more categories based on the family analysis

# The _TARGET_QUESTIONS dict structure:
# _TARGET_QUESTIONS: dict[tuple[str, str], str] = {
#     ("note", "en"): "Which note would you like me to read?",
#     ("note", "hi"): "...",
#     ("note", "hinglish"): "Kaunsa note padhna hai?",
#     ("file", "en"): "Which file would you like me to use?",
#     ("file", "hi"): "...",
#     ("file", "hinglish"): "Kaunsi file use karni hai?",
#     ("app", "en"): "Which application would you like me to open?",
#     ("app", "hi"): "...",
#     ("app", "hinglish"): "Aap kaunsa app kholna chahte hain?",
# }

# I need to add more (category, 'hinglish') entries. Based on the per-case evidence
# from Batch 8D, the missing Hinglish categories include calculator/math and volume.

# Let me add ('calculator', 'hinglish') and ('volume', 'hinglish') entries.
# But I need to figure out the correct category name. From the family analysis:
# - "कैलकुलेटर खोले" maps to family 'app'
# - "आवाज बढ़ाओ" maps to family None
# - "राम kitta" maps to family None

# So I should add entries for the families that already exist: 'note', 'app', 'file'
# And possibly add new categories if needed.

# Let me first find the exact location where to add the new entries
idx = content.find('("app", "hinglish"):')
if idx >= 0:
    # Print context around this line
    # Find the line number
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if '("app", "hinglish")' in line:
            print('Line %d:' % (i+1))
            # Show this line and a few after
            for j in range(i, min(i+5, len(lines))):
                print('  Line %d:' % (j+1), lines[j][:150])
            break
else:
    print('Not found')