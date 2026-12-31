#!/usr/bin/env python3
import subprocess, sys, re

venv_python = r'.venv\Scripts\python.exe'

json_marker = '"historical_reported"'

for run_num in [1, 2, 3]:
    result = subprocess.run(
        [venv_python, '-m', 'pytest', '-q', '--tb=no', '-m', 'not live'],
        capture_output=True
    )
    stdout = result.stdout.decode('utf-8', errors='replace')
    
    # Find where the JSON starts
    json_start = stdout.find(json_marker)
    
    if json_start >= 0:
        dots_section = stdout[:json_start]
        dots = dots_section.count('.')
        Fs = dots_section.count('F')
        T = dots_section.count('T')
        E = dots_section.count('E')
        print(f'Run {run_num}:')
        print(f'  Dots (pass): {dots}')
        print(f'  F (fail): {Fs}')
        print(f'  T (error/broken): {T}')
        print(f'  E (error): {E}')
        print(f'  Total markers: {dots + Fs + T + E}')
    
    # Get summary
    summary_start = stdout.find('short test summary info')
    if summary_start >= 0:
        summary = stdout[summary_start:]
        print(f'  Summary: {summary[:300]}')
    print()