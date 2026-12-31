#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.brain.providers.lmstudio import LMStudioProvider

provider = LMStudioProvider()

# Make a simple chat request to see the output format
try:
    # Simple test request
    responses = list(provider.stream_chat(
        messages=[{"role": "user", "content": "open notepad"}],
        temperature=0.0,
        max_tokens=100,
    ))
    for r in responses:
        print('Role:', r.role)
        print('Content:', r.content[:200] if r.content else 'None')
        print('---')
except Exception as e:
    print('Error:', e)