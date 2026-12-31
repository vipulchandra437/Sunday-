#!/usr/bin/env python3
"""Create backup of current config before changes."""
import shutil
from pathlib import Path

config_path = Path('src/sunday/core/config.py')
backup_path = Path('src/sunday/core/config.py.bak8d')

if config_path.exists():
    shutil.copy2(config_path, backup_path)
    print(f"Backed up {config_path} to {backup_path}")
else:
    print(f"Config not found at {config_path}")