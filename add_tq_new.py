#!/usr/bin/env python3
# Apply NEW-002 fix: Add Hinglish target questions for missing categories

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the _TARGET_QUESTIONS dict closing brace and add entries before it
# The dict ends at line 736 with '}', and _TARGET_ARG_FAMILIES starts at line 738

# I'll add Hinglish target questions for additional categories
# Based on the family analysis, the main categories are 'note', 'app', 'file'
# I'll add entries for 'ram' and 'volume' categories, mapping them to Hindi questions

# The new entries to add (before the closing '}' of _TARGET_QUESTIONS):
#     ("ram", "hinglish"): "RAM kitna hai?",
#     ("volume", "hinglish"): "Volume badhna chahte hain?",

# But I need to be careful about the exact placement. Let me insert before the closing brace.

# Find the position of the closing brace of _TARGET_QUESTIONS
# It's the '}' on the line after ('app', 'hinglish'): ...
tq_close = content.rfind('}\n\n_TARGET_ARG_FAMILIES')
if tq_close >= 0:
    # The closing brace is at tq_close, but I need to add entries BEFORE it
    # Insert new entries before the closing brace
    new_entries = '\n    ("ram", "hinglish"): "RAM kitna hai?",\n    ("volume", "hinglish"): "Volume badhna chahte hain?",\n'
    
    # Insert before the closing brace
    # The closing brace is at tq_close, so I need to insert at tq_close
    # but after the last entry ('app', 'hinglish'): ...
    
    # Actually, let me find the exact position to insert
    # I'll insert after the ('app', 'hinglish') entry and before the closing brace
    
    # Find the ('app', 'hinglish') entry
    app_hinglish_pos = content.find('("app", "hinglish"): "Aap kaunsa app kholna chahte hain?"')
    if app_hinglish_pos >= 0:
        # Insert after this entry, before the closing brace
        insert_pos = app_hinglish_pos + len('    ("app", "hinglish"): "Aap kaunsa app kholna chahte hain?",')
        
        # Verify the context
        context = content[insert_pos:insert_pos+100]
        print('Insert position context:', context[:50])
        
        # Insert the new entries
        new_content = content[:insert_pos] + new_entries + content[insert_pos:]
        
        # But wait - the closing brace might have moved. Let me check.
        # Actually, I should insert before the closing brace of _TARGET_QUESTIONS
        # Let me find the _TARGET_QUESTIONS closing brace more carefully
        
        # Re-search for the closing brace
        tq_close2 = content.rfind('}\n\n_TARGET_ARG_FAMILIES')
        if tq_close2 >= 0:
            # Insert before _TARGET_ARG_FAMILIES
            new_content = content[:tq_close2] + new_entries + content[tq_close2:]
            
            with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', encoding='utf-8') as f:
                f.write(new_content)
            print('New target questions added successfully')
        else:
            print('Could not find _TARGET_QUESTIONS closing brace')
    else:
        print('Could not find (app, hinglish) entry')
else:
    print('Could not find _TARGET_QUESTIONS closing brace position')