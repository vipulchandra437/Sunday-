#!/usr/bin/env python3
"""Create a verified recovery snapshot of critical project files."""
import shutil
import os

src = r'D:\Project Work\sunday'
dst = os.path.join(src, 'recovery_snapshot_init')

os.makedirs(dst, exist_ok=True)

# Copy critical files
files = [
    r'src\sunday\core\semantic_validator.py',
    r'tests\unit\test_hindi_devnagari.py',
    r'tests\unit\test_task_correctness_v2.py',
    r'tests\unit\test_batch2_task_lifecycle.py',
]

for f in files:
    full_src = os.path.join(src, f)
    full_dst = os.path.join(dst, f)
    if os.path.exists(full_src):
        shutil.copy2(full_src, full_dst)
        print(f'Copied: {f}')
    else:
        print(f'NOT FOUND: {f}')

print('Recovery snapshot creation complete')