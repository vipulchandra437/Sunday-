#!/usr/bin/env python3
import sys
sys.path.insert(0, r'D:\Project Work\sunday\src')
sys.path.insert(0, r'D:\Project Work\sunday')
from sunday.brain.providers.lmstudio import LMStudioProvider, ChatRequest
from sunday.core.errors import CancelToken

provider = LMStudioProvider()

# Create a ChatRequest with all required fields
req = ChatRequest(
    request_id="test-001",
    messages=[{"role": "user", "content": "open notepad"}],
    num_ctx=4096,
    max_tokens=50,
    temperature=0.0,
)

# Try to make the request with a cancel token
try:
    responses = list(provider.stream_chat(req, CancelToken()))
    print('Response:')
    for r in responses:
        print('  Role:', r.role)
        print('  Content:', r.content[:200] if r.content else 'None')
        # Check for thought/reasoning contamination
        if r.content:
            lower = r.content.lower()
            if 'thought' in lower or 'reasoning' in lower:
                print('  WARNING: Possible thinking/reasoning contamination!')
            else:
                print('  OK: No thinking/reasoning contamination detected')
except Exception as e:
    print('Error:', type(e).__name__, e)