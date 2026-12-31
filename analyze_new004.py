#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import analyze

# Test multiple requests and check the deterministic field
tests = [
    'open notepad',
    'open calculator',
    'set volume 5',
    'हindi notepad',
    'calculator kholo',
]

print('=== NEW-004: Deterministic routing analysis ===')
for req in tests:
    result = analyze(req)
    # Get the deterministic field
    det = result.deterministic if hasattr(result, 'deterministic') else 'N/A'
    cmd = result.commands[0] if result.commands else None
    print(f'{req[:30]!r}: det={det}, tool={cmd.tool if cmd else None}, args={cmd.args if cmd else None}')