#!/usr/bin/env python3
import subprocess
import shutil
import os
import json
import hashlib
from pathlib import Path

sunday_dir = Path('D:\\Project Work\\sunday')

# Create snapshot directory
snapshot_dir = sunday_dir / 'snapshots' / 'pre_batch8d_qwen3_20261229'
snapshot_dir.mkdir(parents=True, exist_ok=True)

# 1. Git state
result = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True, cwd='D:\\Project Work\\sunday')
with open(snapshot_dir / 'git_head.txt', 'w') as f:
    f.write(result.stdout.strip())

result = subprocess.run(['git', 'diff', '--name-only'], capture_output=True, text=True, cwd='D:\\Project Work\\sunday')
with open(snapshot_dir / 'git_changed_files.txt', 'w') as f:
    f.write(result.stdout)

# 2. All Python source files from key directories
src_dirs = ['src/sunday', 'tests']
for src_dir in src_dirs:
    full_dir = sunday_dir / src_dir
    if full_dir.exists():
        for py_file in full_dir.rglob('*.py'):
            rel_path = py_file.relative_to(sunday_dir)
            shutil.copy2(str(py_file), str(snapshot_dir / rel_path))

# 3. Config.py specifically (with SHA-256)
config_path = sunday_dir / 'src' / 'sunday' / 'core' / 'config.py'
with open(config_path, 'rb') as f:
    config_hash = hashlib.sha256(f.read()).hexdigest()
with open(snapshot_dir / 'config.py.sha256', 'w') as f:
    f.write(config_hash)

# 4. Record VERIFIED_OLLAMA_MODELS content
with open(config_path, 'r', errors='replace') as f:
    config_content = f.read()
brace_start = config_content.find('VERIFIED_OLLAMA_MODELS')
brace_end = brace_start
depth = 0
in_dict = False
for i in range(brace_start, len(config_content)):
    ch = config_content[i]
    if ch == '{':
        depth += 1
        in_dict = True
    elif ch == '}':
        depth -= 1
        if depth == 0 and in_dict:
            brace_end = i + 1
            break

with open(snapshot_dir / 'verified_ollama_models.txt', 'w') as f:
    f.write(config_content[brace_start:brace_end])

# 5. Ollama provider
ollama_path = sunday_dir / 'src' / 'sunday' / 'brain' / 'providers' / 'ollama.py'
if ollama_path.exists():
    shutil.copy2(str(ollama_path), str(snapshot_dir / 'ollama.py'))

# 6. Record all file sizes
with open(snapshot_dir / 'file_sizes.txt', 'w') as f:
    for root, dirs, files in os.walk(snapshot_dir):
        for fname in files:
            fpath = os.path.join(root, fname)
            rel = os.path.relpath(fpath, snapshot_dir)
            size = os.path.getsize(fpath)
            f.write(f'{rel}: {size}\n')

print(f'Snapshot created at: {snapshot_dir}')
print(f'Git HEAD: {subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd="D:\\Project Work\\sunday").stdout.strip()}')
print(f'Config SHA-256: {config_hash}')