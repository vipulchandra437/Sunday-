#!/usr/bin/env python3
# Add missing Hinglish target questions for RAM and volume categories

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The _TARGET_QUESTIONS dict ends at line 736 with '}'
# I need to add entries before this closing brace

# New entries to add for RAM and volume Hinglish clarification
# These are based on the per-case evidence from Batch 8D
new_entries = '''    ("ram", "hinglish"): "RAM kitna hai?",
    ("volume", "hinglish"): "Volume badhna chahte hain?",'''

# Find the position before the closing brace of _TARGET_QUESTIONS
# The closing brace is at the end of the dict, right before _TARGET_ARG_FAMILIES
tq_close = content.rfind('}\n\n_TARGET_ARG_FAMILIES')
if tq_close >= 0:
    # Insert the new entries before the closing brace
    # But I need to add them after the last existing entry ('app', 'hinglish')
    
    # Find the ('app', 'hinglish') entry
    app_hinglish_pos = content.find('("app", "hinglish"): "Aap kaunsa app kholna chahte hain?"')
    if app_hinglish_pos >= 0:
        # Insert after this entry
        insert_pos = app_hinglish_pos + len('    ("app", "hinglish"): "Aap kaunsa app kholna chahte hain?",')
        
        # Verify the context
        context = content[insert_pos:insert_pos+100]
        print('Insert context:', context[:50])
        
        # Insert the new entries
        new_content = content[:insert_pos] + new_entries + content[insert_pos:]
        
        # Now move the closing brace after the new entries
        # Find the current _TARGET_QUESTIONS closing brace
        tq_close2 = new_content.rfind('}\n\n_TARGET_ARG_FAMILIES')
        if tq_close2 >= 0:
            # Move the closing brace after the new entries
            # The new entries are already inserted, so the closing brace should be after them
            # Actually, I need to check if the insertion point is before the closing brace
            
            # Let me just check if the structure is correct now
            # Count the entries
            count_before = new_content[:tq_close2].count('(')
            count_after = new_content[tq_close2:].count('(')
            print(f'Entries before brace: {count_before}, after: {count_after}')
            
            with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', encoding='utf-8') as f:
                f.write(new_content)
            print('RAM and volume target questions added successfully')
        else:
            print('Could not find _TARGET_ARG_FAMILIES after insertion')
    else:
        print('Could not find (app, hinglish) entry')
else:
    print('Could not find _TARGET_QUESTIONS closing brace')