#!/usr/bin/env python3
# Fix the _CUES dict structure in semantic_validator.py

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# The _CUES dict should have all pattern entries followed by },
# and the dict itself should close with } at the end
# Let me find where the _CUES dict should close

# Find the _CUES dict opening
cues_open = content.find('_CUES: dict')
if cues_open >= 0:
    # Find where it should close - look for the last '},' followed by '}' 
    # or just find the last pattern entry and add the closing }
    
    # Let me check the current structure
    # The dict should contain entries from "notes" to "check"
    # Each entry is: "name": re.compile(...), re.I,
    
    # Let me find the "check" entry
    check_idx = content.find('"check"')
    if check_idx >= 0:
        print('"check" found at position', check_idx)
        # Print surrounding context
        snippet = content[check_idx:check_idx+200]
        print('Context around "check":')
        # Print line by line
        lines = snippet.split('\n')
        for i, line in enumerate(lines[:10]):
            print('  %d: %s' % (i, line[:100]))
    else:
        print('"check" not found')
    
    # Let me find the last 're.compile' entry and ensure the dict closes properly
    # The _CUES dict should end with '}' after all entries
    # Let me find the last occurrence of '    },' followed by lines until '}'
    
    # Actually, let me just count the braces
    open_braces = content.count('{')
    close_braces = content.count('}')
    print('Open braces:', open_braces)
    print('Close braces:', close_braces)
    
    # The _CUES dict should have one more open than close (for the dict itself)
    # Or they should be balanced within the file
    print('Balance:', open_braces - close_braces)
