#!/usr/bin/env python3
import os
path = r'D:\Project Work\sunday\docs\PHASE_STATUS.md'
with open(path, 'r', encoding='utf-8-sig', errors='replace') as f:
    print(f.read()[:5000])