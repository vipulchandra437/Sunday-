#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.brain.providers.lmstudio import LMStudioProvider, ChatRequest
import json

provider = LMStudioProvider()

# Create a ChatRequest
req = ChatRequest(
    model=provider.model,
    temperature=0.0,
    max_tokens=50,
    stream=False,
)

# Set the prompt
req.prompt = "open notepad"

# Convert to dict to see the structure
req_dict = req.model_dump()
print('ChatRequest structure:')
for k, v in req_dict.items():
    if k == 'messages':
        print(f'  {k}: [{len(v)} messages]')
        for m in v:
            print(f'    role={m.role}, content={m.content[:50]!r}')
    else:
        print(f'  {k}: {v}')

# Try to make the request
try:
    responses = list(provider.stream_chat(req))
    print('\\nResponse:')
    for r in responses:
        print('  Role:', r.role)
        print('  Content:', r.content[:200] if r.content else 'None')
except Exception as e:
    print('\\nError:', e)