#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
from sunday.core.semantic_validator import _CUES
p = _CUES['apps']
f = open('pattern_output.txt', 'w', errors='replace')
f.write('Pattern: ' + p.pattern)
f.write('\nFlags: ' + str(p.factors if hasattr(p, 'flags') else p.flags))
f.close()
print('Done')
