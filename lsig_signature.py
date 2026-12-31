#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.brain.providers.lmstudio import LMStudioProvider
import inspect
sig = inspect.signature(LMStudioProvider.stream_chat)
with open('sig.txt', 'w') as f:
    f.write(str(sig))
print('Signature written')