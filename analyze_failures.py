#!/usr/bin/env python3
import subprocess, sys, re

venv_python = r'.venv\Scripts\python.exe'

result = subprocess.run(
    [venv_python, '-m', 'pytest', '-m', 'not live', '-ra', '--tb=short'],
    capture_output=True
)
stdout = result.stdout.decode('utf-8', errors='replace')

# Parse failures with their reasons
lines = stdout.split('\n')
current_test = None
current_reason = []

for line in lines:
    # Match FAILED lines
    failed_match = re.match(r'FAILED (.+)', line)
    if failed_match:
        if current_test and current_reason:
            print(f'{current_test}: {" ".join(current_reason)}')
        current_test = failed_match.group(1).strip()
        current_reason = []
    # Match error reason lines (lines starting with directories or error info)
    elif current_test and line.strip().startswith('tests/'):
        # This is part of the failure details
        current_reason.append(line.strip())

# Print last test
if current_test and current_reason:
    print(f'{current_test}: {" ".join(current_reason)}')

print()
print('=== SUMMARY ===')
pass_count = len(re.findall(r'PASSED', stdout.upper()))
fail_count = len(re.findall(r'FAILED', stdout))
print(f'Fail count from FAILED: {fail_count}')