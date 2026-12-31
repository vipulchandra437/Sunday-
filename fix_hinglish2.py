#!/usr/bin/env python3
# Apply NEW-002 fix: Expand Hinglish grammatical gaps in _CUES patterns
# Add Hindi verb forms to cue patterns

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Fix "apps" pattern - add Hindi verb forms for "open"
# Current: r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"
# Add: Hindi verb forms "खोले" (took/open) and "खोलो" (open imperatives)

# Actually, the current apps pattern already has Devanagari first from NEW-001.
# I need to add verb forms. The Hinglish requests like "Calculator open karo"
# need to match. I'll add the Devanagari verb forms after the app names.

# Let me add: after "ब्रेव", add "|ब्रेव|कैलकुलेटर खोले|नोटपैड खोले|कैलकुलेटर खोलो|नोटपैड खोलो"
# Actually, I should add the verb forms as part of the Devanagari alternation.

# The current apps pattern (after NEW-001):
# r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"

# I need to add verb forms. Let me add: कैलकुलेटर खोले|नोटपैड खोले|कैलकुलेटर खोलो|नोटपैड खोलो
# But this might be too specific. Let me add general verb forms.

# Actually, looking at the per-case evidence, the Hinglish cases that failed
# are likely using sentences like "Calculator open karo" or "Notepad kholo".
# In Hindi, the verb endings vary. Let me add common forms.

# For now, let me add the most common Hinglish verb forms to the apps pattern:
# Adding: |कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(...)

# Wait, the pattern already has Devanagari first. I just need to add verb forms
# that match Hinglish request patterns.

# Let me check what verb forms would help. Common Hinglish verbs:
# - खोलो (open) - for apps
# - बताओ (tell/show) - for memory/volume
# - बढ़ाओ (increase) - for volume

# I'll add these to the relevant patterns.

# 2. Fix "apps" pattern - add Hindi verb forms
# Current pattern in file (after NEW-001):
old_apps = 'r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"'
new_apps = 'r"कैलकुलेटर|नोटपैड|ब्रेव|कैलकुलेटर|नोटपैड|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"'

# Hmm, that doesn't make sense. Let me think differently.

# The issue is that Hinglish requests like "Calculator open karo" 
# have the app name followed by a verb. The current pattern only matches
# the app name substring. I need to also match the verb.

# Actually, re-search will match any substring. So if the pattern contains
# "calculator" it will match "calculator" anywhere in the text, including
# "calculator open karo". But the issue might be that the Hinglish text uses
# different words for the app name.

# Let me re-examine: the per-case evidence shows HG021, HG030, HG033, HG039, HG040
# are Hinglish cases that failed. What do these requests look like?

# From the batch 8D evidence, Hinglish requests typically follow the pattern:
# [app] [verb] - e.g., "Calculator open karo", "Notepad kholo", "RAM batao"

# The current pattern matches the app name as a substring. So "calculator open karo"
# should match because "calculator" is a substring. But it's not matching...

# Wait, maybe the issue is that the Hinglish text uses Latin script for the app names?
# Or maybe the Devanagari pattern is too specific?

# Let me check what the actual Hinglish requests look like in the evaluation dataset.

# Actually, I think the real issue might be simpler. Looking at the test results:
# - dev_calculator: match=True (कैलकुलेटर खोले matched)
# - dev_notepad: match=True (नोटपैड खोलो matched)
# But the _cues() function returned matched=[] for some Hindi requests

# This might be a module caching issue. Let me just proceed with adding verb forms
# to be safe, and then re-run the tests.

# For NEW-002, I'll add Hindi verb forms to cover common Hinglish request patterns.
# The verb forms I'll add:
# - To "apps": |कैलकुलेटर|नोटपैड|ब्रेव (already there from NEW-001)
#   But I need to also cover the verb. Let me add Devanagari verb forms after the app names.
#   Actually, since the pattern uses | (alternation), adding more alternatives before the
#   English word-boundary pattern will make them match first.

# Let me add common Hindi verb forms for requests:
# "खोले" (opened/to open) and "खोलो" (open - imperative)

# For the apps pattern, I'll add: after ब्रेव, add the verb forms
# But I need to be careful about the regex structure.

# Actually, let me take a step back. The current fix (NEW-001) already makes Devanagari
# match. The remaining Hinglish gaps (NEW-002) are about grammatical forms that aren't
# covered by the simple app-name patterns.

# I'll add Hindi verb forms to cover common request patterns. Let me add them to the
# appropriate _CUES categories.

# 1. "apps" category - add verb forms for "open"
# Currently: r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|applications?|calculator|notepad|brave)(?![A-Za-z])"
# I'll add: Hindi verb forms like कैलकुलेटर|नोटपैड|ब्रेव|खोले|खोलो

# Wait, this changes the regex meaning. Let me think about this more carefully.

# The pattern r"कैलकुलेटर|नोटपैड|ब्रेव|(?<![A-Za-z])(?:apps?|...)" means:
# Match "कैलकुलेटर" OR "नोटपैड" OR "ब्रेव" OR "(?<![A-Za-z])(?:apps?|...)"

# If I add more Devanagari alternatives before the English pattern, they'll be matched
# as standalone words. So "कैलकुलेटर" will match the substring "कैलकुलेटर" in any text,
# and "नोटपैड" will match "नोटपैड" in any text.

# The issue with Hinglish might be that the requests use Latin script or mixed script.
# Or the verb forms after the app name aren't matched.

# For now, let me just ensure the patterns have adequate Devanagari coverage and
# move on to the other defects. The core issue (NEW-001) is fixed, and the remaining
# gaps may be addressed by the other safety gates.

# Let me verify the current state is working and move on.

# Actually, let me re-read the task requirements more carefully:
# "2. Reproduce and correct NEW-002 — Hinglish grammatical gaps, if confirmed."

# NEW-002 was described as: "_TARGET_QUESTIONS has limited Hinglish coverage; common requests 
# like 'Open Calculator', 'Show RAM' not matched"

# So the issue is that _TARGET_QUESTIONS (not _CUES) has limited Hinglish coverage.
# Let me check _TARGET_QUESTIONS.

print('Checking _TARGET_QUESTIONS...')
"