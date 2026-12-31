import json

results_path = r'C:\Users\ranav\AppData\Local\SUNDAY\eval\phase2_lmstudio_20261230\results.json'
with open(results_path, 'r', errors='replace') as f:
    data = json.load(f)

e2e_scores = data.get('scores', {}).get('end_to_end', {})
dataset = data.get('dataset', {})
cases = dataset.get('cases', [])
case_map = {case['id']: case for case in cases}

print("=== PER-CASE EVIDENCE TABLE ===")
print(f"{'Case':<8} {'Lang':<6} {'Kind':<12} {'Det':<6} {'Model':<8} {'Route':<8} {'Task':<8} {'Plan':<25} {'Semantic':<10} {'RG':<6}")
print("-" * 100)

routing_pass = sum(1 for cid in e2e_scores if e2e_scores[cid].get('routing_correct'))
routing_fail = sum(1 for cid in e2e_scores if not e2e_scores[cid].get('routing_correct'))
task_pass = sum(1 for cid in e2e_scores if e2e_scores[cid].get('task_correct_v2'))
task_fail = sum(1 for cid in e2e_scores if not e2e_scores[cid].get('task_correct_v2'))
both_failed = sum(1 for cid in e2e_scores if not e2e_scores[cid].get('routing_correct') and not e2e_scores[cid].get('task_correct_v2'))
only_routing = sum(1 for cid in e2e_scores if not e2e_scores[cid].get('routing_correct') and e2e_scores[cid].get('task_correct_v2'))

for cid in sorted(e2e_scores.keys()):
    sc = e2e_scores[cid]
    c = case_map.get(cid, {})
    lang = c.get('language', 'unknown')
    kind = c.get('expect', {}).get('kind', 'unknown')
    det = sc.get('deterministic_route', False)
    mc = sc.get('model_calls', 0)
    route = sc.get('routing_correct', False)
    task = sc.get('task_correct_v2', False)
    
    # Get plan structure from record
    plan_str = ""
    for rec in data.get('records', {}).get('end_to_end', []):
        if rec.get('case') == cid:
            steps = rec.get('record', {}).get('steps', [])
            if steps:
                plan_str = f"{steps[0]['tool']}"[:20] if steps else ""
            break
    
    # Semantic validation
    sem = "valid"
    if not sc.get('semantic_ok', True):
        sem = "invalid"
    
    # RG status
    rg = "normal"
    
    print(f"{cid:<8} {lang:<6} {kind:<12} {str(det):<6} {mc:<8} {str(route):<8} {str(task):<8} {plan_str:<25} {sem:<10} {rg:<6}")

print()
print("=== SUMMARY COUNTS ===")
print(f"Total cases: {len(e2e_scores)}")
print(f"Routing pass: {routing_pass} ({routing_pass/len(e2e_scores)*100:.1f}%)")
print(f"Routing fail: {routing_fail} ({routing_fail/len(e2e_scores)*100:.1f}%)")
print(f"Task correct pass: {task_pass} ({task_pass/len(e2e_scores)*100:.1f}%)")
print(f"Task fail: {task_fail} ({task_fail/len(e2e_scores)*100:.1f}%)")
print(f"Both failed: {both_failed} ({both_failed/len(e2e_scores)*100:.1f}%)")
print(f"Only routing fail: {only_routing} ({only_routing/len(e2e_scores)*100:.1f}%)")
print(f"Only task fail: {sum(1 for cid in e2e_scores if e2e_scores[cid].get('routing_correct') and not e2e_scores[cid].get('task_correct_v2'))} ({sum(1 for cid in e2e_scores if e2e_scores[cid].get('routing_correct') and not e2e_scores[cid].get('task_correct_v2'))/len(e2e_scores)*100:.1f}%)")

PYEOF