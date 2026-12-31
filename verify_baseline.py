#!/usr/bin/env python
"""Verify the 1009-test baseline and key changes."""
import subprocess
import sys

print("=== BASELINE VERIFICATION ===")
print()

# 1. Run pytest for key test suites
result = subprocess.run(
    [sys.executable, '-m', 'pytest', '-q', '-m', 'not live', 'tests/unit/test_ollama_provider.py'],
    capture_output=True, text=True, cwd='D:\\Project Work\\sunday'
)
print(f"test_ollama_provider.py: {'PASSED' if result.returncode == 0 else 'FAILED'}")
if result.stdout:
    # Count PASSED lines
    passed = result.stdout.count('PASSED')
    failed = result.stdout.count('FAILED')
    print(f"  PASSED={passed} FAILED={failed}")

# 2. Run config import test
try:
    from src.sunday.core.config import VERIFIED_OLLAMA_MODELS
    models = VERIFIED_OLLAMA_MODELS
    print(f"\nconfig.py VERIFIED_OLLAMA_MODELS: {len(models)} models")
    for m, d in models.items():
        print(f"  {m}: {d}")
except Exception as e:
    print(f"\nconfig.py import error: {e}")

# 3. Check config.py doesn't have qwen3:4b placeholder
with open('src/sunday/core/config.py', 'r', errors='replace') as f:
    config_content = f.read()
if 'qwen3:4b' in config_content:
    print("WARNING: qwen3:4b still present in config.py')
else:
    print("\nconfig.py: qwen3:4b placeholder removed (correct)")

# 4. Check ollama provider has think: False
with open('src/sunday/brain/providers/ollama.py', 'r', errors='replace') as f:
    provider_content = f.read()
if '"think": False' in provider_content:
    print("ollama.py: think: False present (correct)")
else:
    print("WARNING: think: False missing from ollama.py")

# 5. Run ruff check
result = subprocess.run(
    [sys.executable, '-m', 'ruff', 'check', 'src', 'tests'],
    capture_output=True, text=True, cwd='D:\\Project Work\\sunday'
)
print(f"\nruff check: exit={result.returncode}")
if result.stdout:
    print(f"  {result.stdout[:200]}")

# 6. Run ruff format check
result = subprocess.run(
    [sys.executable, '-m', 'ruff', 'format', '--check', 'src', 'tests'],
    capture_output=True, text=True, cwd='D:\\Project Work\\sunday'
)
print(f"ruff format: exit={result.returncode}")
if result.stdout:
    print(f"  {result.stdout[:200]}")

print("\n=== VERIFICATION COMPLETE ===")