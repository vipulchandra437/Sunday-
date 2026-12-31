#!/usr/bin/env python3
with open('src/sunday/core/config.py', 'r', errors='replace') as f:
    content = f.read()

# Find and remove the qwen3:4b placeholder from VERIFIED_OLLAMA_MODELS
# The pattern is: after "llama3.2:latest": "a80c4f17acd5", there should be no qwen3:4b entry
# We need to remove lines containing qwen3:4b with its digest placeholder

# Find the VERIFIED_OLLAMA_MODELS block
start = content.find('VERIFIED_OLLAMA_MODELS')
if start == -1:
    print('VERIFIED_OLLAMA_MODELS not found')
    exit(0)

# Find the closing brace of the dict
depth = 0
in_dict = False
brace_end = start
for i in range(start, len(content)):
    ch = content[i]
    if ch == '{':
        depth += 1
    elif ch == '}':
        depth -= 1
        if depth == -1:  # We went past the first level
            brace_end = i
            break

# Check if qwen3:4b is in this block
qwen_marker = 'qwen3:4b'
if qwen_marker in content[start:brace_end]:
    # Remove the qwen3:4b line and its comment lines
    lines = content[start:brace_end].split('\n')
    new_lines = []
    skip_until_brace = False
    for line in lines:
        if 'qwen3:4b' in line:
            skip_until_brace = True
            continue
        if skip_until_brace:
            # Skip the comment lines too
            if '# qwen3' in line or 'Digest prefix' in line:
                continue
            else:
                skip_until_brace = False
                new_lines.append(line)
        else:
            new_lines.append(line)
    
    new_block = '\n'.join(new_lines)
    content = content[:start] + new_block + content[brace_end:]
    
    with open('src/sunday/core/config.py', 'w', errors='replace') as f:
        f.write(content)
    print('Removed qwen3:4b placeholder from VERIFIED_OLLAMA_MODELS')
else:
    print('qwen3:4b not found in VERIFIED_OLLAMA_MODELS (already removed or never added)')
"