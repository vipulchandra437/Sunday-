import subprocess
import os

print("=== OLLAMA CHECK ===")

# Check if ollama command exists
result = subprocess.run(['cmd', '/c', 'where ollama'], capture_output=True, text=True)
print(f"where ollama: exit={result.returncode}")
print(f"  stdout: {result.stdout.strip()[:200]}")
print(f"  stderr: {result.stderr.strip()[:200]}")

# Check Ollama directory
local_appdata = os.environ.get('LOCALAPPDATA', '')
ollama_dir = os.path.join(local_appdata, 'Ollama')
result = subprocess.run(['cmd', '/c', 'dir', ollama_dir], capture_output=True, text=True)
print(f"\nOllama dir ({ollama_dir}): exit={result.returncode}")
if result.stdout:
    print(f"  stdout: {result.stdout[:300]}")

# Check registry
result = subprocess.run(['cmd', '/c', 'reg', 'query', 'HKLM\\SOFTWARE\\Ollama', '/v', 'InstallPath'], capture_output=True, text=True)
print(f"\nReg HKLM: exit={result.returncode}")
if result.stdout:
    print(f"  stdout: {result.stdout[:300]}")

result = subprocess.run(['cmd', '/c', 'reg', 'query', 'HKCU\\SOFTWARE\\Ollama', '/v', 'InstallPath'], capture_output=True, text=True)
print(f"\nReg HKCU: exit={result.returncode}")
if result.stdout:
    print(f"  stdout: {result.stdout[:300]}")

# Check LM Studio
result = subprocess.run(['cmd', '/c', 'where lms'], capture_output=True, text=True)
print(f"\nwhere lms: exit={result.returncode}")
if result.stdout:
    print(f"  stdout: {result.stdout[:200]}")

# Check config.py for model settings
print("\n=== CONFIG.PY MODEL SETTINGS ===")
import sys
sys.path.insert(0, 'src')
from pathlib import Path
text = Path('src/sunday/core/config.py').read_text(encoding='utf-8')
# Print lines about model or ollama
for i, line in enumerate(text.split('\n'), 1):
    if 'ollama' in line.lower() or 'model' in line.lower() or 'llama' in line.lower() or 'qwen' in line.lower():
        print(f"  {i}: {line[:150]}")

# Check LM Studio config
print("\n=== LM STUDIO SETTINGS ===")
lmstudio_path = Path('src/sunday/brain/providers/lmstudio.py')
if lmstudio_path.exists():
    text = lmstudio_path.read_text(encoding='utf-8')
    for i, line in enumerate(text.split('\n'), 1):
        if 'model' in line.lower() or 'qwen' in line.lower() or 'ollama' in line.lower():
            print(f"  {i}: {line[:150]}")
else:
    print("  lmstudio.py not found")

# Check hardware
import psutil
mem = psutil.virtual_memory()
print(f"\n=== HARDWARE ===")
print(f"Total RAM: {mem.total // (1024**3)} GB")
print(f"Available RAM: {mem.available // (1024**3)} GB")

print("\n=== DONE ===")