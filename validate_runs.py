#!/usr/bin/env python3
import subprocess, sys

sys.path.insert(0, r'D:\Project Work\sunday')
results = []

for run_num in range(1, 4):
    # Run the full evaluation suite (unit tests)
    result = subprocess.run(
        ['python3', '-m', 'pytest', 'tests/unit/test_task_correctness_v2.py', '-v'],
        cwd=r'D:\Project Work\sunday',
        capture_output=True, text=True
    )
    
    run_data = {
        'run': run_num,
        'pytest_rc': result.returncode,
    }
    results.append(run_data)
    print(f'Run {run_num}: pytest rc={result.returncode}')

# Summary
print()
print('=== Three consecutive offline validation results ===')
for r in results:
    print(f'  Run {r["run"]}: pytest rc={r["pytest_rc"]}')

all_pass = all(r['pytest_rc'] == 0 for r in results)
print()
if all_pass:
    print('All 3 runs PASSED - no test failures')
else:
    print('Some runs had failures')
