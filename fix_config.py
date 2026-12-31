#!/usr/bin/env python
# Fix config.py by removing qwen3:4b placeholder from VERIFIED_OLLAMA_MODELS
import sys

try:
    with open('src/sunday/core/config.py', 'r', errors='replace') as f:
        content = f.read()
except Exception as e:
    print(f"Error reading config: {e}")
    sys.exit(1)

# Find VERIFIED_OLLAMA_MODELS block
block_start = content.find('VERIFIED_OLLAMA_MODELS')
if block_start == -1:
    print('VERIFIED_OLLAMA_MODELS not found')
    sys.exit(0)

# Find closing brace of the dict
depth = 0
in_block = False
block_end = block_start
for i in range(block_start, len(content)):
    ch = content[i]
    if ch == '{':
        depth += 1
        in_block = True
    elif ch == '}':
        depth -= 1
        if depth == 0 and in_block:
            block_end = i + 1
            break

# Check if qwen3:4b is in the block
block = content[block_start:block_end]
if 'qwen3:4b' not in block:
    print('qwen3:4b not found in VERIFIED_OLLAMA_MODELS (already removed or never added)')
    sys.exit(0)

print(f'Found qwen3:4b in VERIFIED_OLLAMA_MODELS block (indices {block_start}-{block_end})')

# Remove qwen3:4b entry and its comment lines from the block
lines = block.split('\n')
new_lines = []
in_qwen_section = False

for line in lines:
    if 'qwen3:4b' in line:
        in_qwen_section = True
        continue
    if in_qwen_section:
        # Skip comment lines about qwen3
        if '# qwen3' in line or 'Digest prefix' in line:
            continue
        else:
            in_qwen_section = False
            new_lines.append(line)
    else:
        new_lines.append(line)

new_block = '\n'.join(new_lines)
new_content = content[:block_start] + new_block + content[block_end:]

with open('src/sunday/core/config.py', 'w', errors='replace') as f:
    f.write(new_content)

print('Successfully removed qwen3:4b placeholder from VERIFIED_OLLAMA_MODELS')