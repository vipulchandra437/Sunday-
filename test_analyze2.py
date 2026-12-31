#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import analyze

# Test the analyze function with various requests
tests = [
    'open notepad',
    'open calculator', 
    'set volume 5',
]

print('=== Analyze function tests ===')
for req in tests:
    try:
        result = analyze(req)
        # Print the result structure
        print(f'Request: {req[:40]!r}')
        print(f'Result type: {type(result)}')
        print(f'Result dir: {[a for a in dir(result) if not a.startswith(\"_\")][:10]}')
        # Try accessing common attributes
        for attr in ['category', 'intent', 'deterministic', 'cues', 'errors']:
            try:
                val = getattr(result, attr, 'N/A')
                print(f'  .{attr} = {val}')
            except:
                print(f'  .{attr} = <error>')
        print()
    except Exception as e:
        print(f'Request: {req[:40]!r}: ERROR - {type(e).__name__}: {e}')
        print()