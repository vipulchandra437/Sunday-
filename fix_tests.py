#!/usr/bin/env python3
with open('tests/unit/test_ollama_provider.py', 'r', encoding='utf-8', errors='replace') as f:
    content = f.read()

# Replace the broken test function
old_func = """def test_qwen3_thinking_field_stripped_from_content() -> None:
    """verify that a model-provided thought field does not contaminate content.

    Qwen3 may embed reasoning in the stream; SUNDAY's _handle_record extracts only
    the `content` field from the message dict, ignoring `thought` or any other keys.
    """
    def handler(request: httpx.Request) -> httpx.Response:
        return stream_response(
            [
                ndjson(
                    {"message": {"role": "assistant", "content": "The answer is 42.", "thought": "reasoning about the question"}, "done": False,
                ),
                ndjson({"message": {"role": "assistant", "content": ""}, "done": True}),
            ]
        )

    provider = make_provider(handler)
    try:
        result = "".join(provider.stream_chat(make_request(), CancelToken()))
        # Only the content field should appear; thought is ignored by _handle_record.
        assert result == "The answer is 42."
    finally:
        provider.close()"""

new_func = """def test_qwen3_thinking_field_stripped_from_content() -> None:
    """verify that a model-provided thought field does not contaminate content.

    Qwen3 may embed reasoning in the stream; SUNDAY's _handle_record extracts only
    the `content` field from the message dict, ignoring `thought` or any other keys.
    """
    def handler(request: httpx.Request) -> httpx.Response:
        return stream_response(
            [
                ndjson(
                    {"message": {"role": "assistant", "content": "The answer is 42.", "thought": "reasoning about the question"}, "done": False,
                ),
                ndjson({"message": {"role": "assistant", "content": ""}, "done": True}),
            ]
        )

    provider = make_provider(handler)
    try:
        result = "".join(provider.stream_chat(make_request(), CancelToken()))
        # Only the content field should appear; thought is ignored by _handle_record.
        assert result == "The answer is 42."
    finally:
        provider.close()"""

if old_func in content:
    content = content.replace(old_func, new_func)
    with open('tests/unit/test_ollama_provider.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Fixed!')
else:
    print('Old function not found')
    # Show relevant area
    idx = content.find('test_qwen3_thinking')
    if idx >= 0:
        print(content[idx:idx+500])