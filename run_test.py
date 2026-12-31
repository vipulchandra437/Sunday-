#!/usr/bin/env python3
import subprocess, sys

venv_python = r'.venv\Scripts\python.exe'

# Run just one failing test with verbose output
result = subprocess.run(
    [venv_python, '-m', 'pytest', 'tests/security/test_batch8a_browser_dependency.py::test_incomplete_dependent_browser_plan_is_never_executed[EN039-Open https://example.com and then read the tab.-first_step0-missing a requested action: browser run]', 
    '-v', '--tb=long', '-m', 'not live'],
    capture_output=True
)
stdout = result.stdout.decode('utf-8', errors='replace')
stderr = result.stderr.decode('utf-8', errors='replace')
print('Return code:', result.returncode)
print('STDOUT:')
print(stdout[:3000])
print('STDERR:')
print(stderr[:1000])