import json, os

results_path = r'C:\Users\ranav\AppData\Local\SUNDAY\eval\phase2_lmstudio_20261230\results.json'
with open(results_path, 'r', errors='replace') as f:
    data = json.load(f)

e2e_scores = data.get('scores', {}).get('end_to_end', {})
dataset = data.get('dataset', {})
cases = dataset.get('cases', [])
case_map = {case['id']: case for case in cases}

print("=== FULL ROUTING RESULTS ===")
for cid in sorted(e2e_scores.keys()):
    score = e2e_scores[cid]
    routing = score.get('routing_correct', False)
    task_correct = score.get('task_correct_v2', False)
    det = score.get('deterministic_route', False)
    mc = score.get('model_calls', 0)
    kind = case_map.get(cid, {}).get('expect', {}).get('kind', 'unknown')
    lang = case_map.get(cid, {}).get('language', 'unknown')
    print(f"  {cid}: routing={routing} task_correct={task_correct} det={det} model_calls={mc} kind={kind} lang={lang}")

print()
print("=== TASK CORRECT V2 RESULTS ===")
for cid in sorted(e2e_scores.keys()):
    score = e2e_scores[cid]
    tc = score.get('task_correct_v2', False)
    print(f"  {cid}: task_correct={tc}")

print()
print("=== FAILED ROUTING CASES ===")
failed_routing = [cid for cid in e2e_scores if not e2e_scores[cid].get('routing_correct', False)]
for cid in sorted(failed_routing):
    score = e2e_scores[cid]
    kind = case_map.get(cid, {}).get('expect', {}).get('kind', 'unknown')
    lang = case_map.get(cid, {}).get('language', 'unknown')
    print(f"  {cid}: kind={kind} lang={lang}")

print()
print("=== FAILED TASK-CORRECTNESS CASES ===")
failed_task = [cid for cid in e2e_scores if not e2e_scores[cid].get('task_correct_v2', False)]
for cid in sorted(failed_task):
    score = e2e_scores[cid]
    kind = case_map.get(cid, {}).get('expect', {}).get('kind', 'unknown')
    lang = case_map.get(cid, {}).get('language', 'unknown')
    print(f"  {cid}: kind={kind} lang={lang}")

print()
print("=== SUMMARY ===")
print(f"Total cases: {len(e2e_scores)}")
print(f"Full routing passed: {sum(1 for cid in e2e_scores if e2e_scores[cid].get('routing_correct'))}")
print(f"Full routing failed: {len(failed_routing)}")
print(f"Task correct passed: {sum(1 for cid in e2e_scores if e2e_scores[cid].get('task_correct_v2'))}")
print(f"Task correct failed: {len(failed_task)}")
print(f"Both failed: {set(failed_routing) & set(failed_task)}")
print(f"Only routing failed: {set(failed_routing) - set(failed_task)}")
print(f"Only task correct failed: {set(failed_task) - set(failed_routing)}")

PYEOF