#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import analyze, _CUES, _TARGET_QUESTIONS, _requested_actions

# Test the analyze function with various requests
tests = [
    'open notepad',
    'open calculator',
    'set volume 5',
    'हindi notepad',
    'calculator kholo',
]

print('=== Analyze function tests ===')
with open('analyze_results.txt', 'w', encoding='utf-8') as f:
    for req in tests:
        try:
            result = analyze(req)
            line = f'{req[:40]!r}: category={result.intent.category}, det={result.deterministic}, cues={list(result.cues.keys())}'
            f.write(line + '\n')
            print(line)
        except Exception as e:
            line = f'{req[:40]!r}: ERROR - {type(e).__name__}'
            f.write(line + '\n')
            print(line)