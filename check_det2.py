#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.core.semantic_validator import analyze

# Test multiple requests and check the deterministic field
tests = [
    ('open notepad',),
    ('open calculator',),
    ('set volume 5',),
    ('हindi notepad',),
    ('calculator kholo',),
]

with open('det_results2.txt', 'w', encoding='utf-8') as f:
    for req in tests:
        result = analyze(req[0])
        det = result.deterministic if hasattr(result, 'deterministic') else 'N/A'
        cmd = result.commands[0] if result.commands else None
        det_str = str(det) if det != 'N/A' else 'N/A'
        tool_str = cmd.tool if cmd else 'None'
        args_str = str(cmd.args) if cmd else 'None'
        line = req[0][:30] + ': det=' + det_str + ', tool=' + tool_str + ', args=' + args_str
        f.write(line + '\n')
        print(line)