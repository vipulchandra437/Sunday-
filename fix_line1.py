#!/usr/bin/env python3
# Fix line 1 of semantic_validator.py - docstring and import need separate lines

with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'r', errors='replace') as f:
    content = f.read()

# The first line should be just the docstring start, then a blank line, then from __future__
# Currently it's merged. Let me fix it.

# Find and replace the merged line
old = '"""Independent semantic validation: a schema-valid plan can still be wrong.Deterministic comparison against the explicit user request wherever possible.This layer never silently "corrects" a target or number, and it cannot provearbitrary natural-language intent - unverifiable cases are sent to clarification."""from __future__ import annotations'
new = '"""Independent semantic validation: a schema-valid plan can still be wrong.Deterministic comparison against the explicit user request wherever possible.This layer never silently "corrects" a target or number, and it cannot provearbitrary natural-language intent - unverifiable cases are sent to clarification."""\nfrom __future__ import annotations'

if old in content:
    content = content.replace(old, new)
    with open(r'D:\Project Work\sunday\src\sunday\core\semantic_validator.py', 'w', errors='replace') as f:
        f.write(content)
    print('Line 1 fixed')
else:
    print('Pattern not found')
