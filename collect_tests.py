#!/usr/bin/env python3
import subprocess, sys, re, os

venv_python = r'.venv\Scripts\python.exe'

# Run the collection command exactly as specified
result = subprocess.run(
    [venv_python, '-m', 'pytest', '--collect-only', '-q', '-m', 'not live'],
    capture_output=True
)
stdout = result.stdout.decode('utf-8', errors='replace')
stderr = result.stderr.decode('utf-8', errors='replace')

# Save the output
with open('batch8e_collection.txt', 'w', encoding='utf-8', errors='replace') as f:
    f.write(stdout)
    f.write(stderr)

print('Return code:', result.returncode)
print('STDOUT length:', len(stdout))
print('STDERR length:', len(stderr))

# Try to extract the test count summary
# Look for patterns like "X tests collected" or file: N patterns
# Find all 'filename: N' patterns at the end of output
matches = re.findall(r'[<>/\\w.\-]+\.py:\s*(\d+)', stdout)
# Filter to only test-related files
test_matches = [m for m in matches if m.isdigit()]

print(f'Found {len(test_matches)} file counts')
if test_matches:
    total = sum(int(m) for m in test_matches)
    print(f'Total collected tests: {total}')
    
# Also try finding the summary line
for line in stdout.split('\n'):
    if 'collected' in line.lower() and 'passed' not in line.lower():
        print(f'Collection line: {line[:200]}')
    
# Print the last few lines which usually have the summary
lines = stdout.split('\n')
for line in lines[-5:]:
    print(f'Last line: {line[:200]}' if line else 'empty line')