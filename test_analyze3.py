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
        print('Request:', req[:40])
        print('Result type:', type(result).__name__)
        # Try accessing common attributes
        for attr in ['category', 'intent', 'deterministic', 'cues', 'errors']:
            try:
                val = getattr(result, attr, 'N/A')
                print('  .' + attr + ' =', val)
            except Exception as e:
                print('  .' + attr + ' = <error: ' + str(e) + '>')
        print()
    except Exception as e:
        print('Request:', req[:40], ': ERROR -', type(e).__name__, str(e)[:100])
        print()