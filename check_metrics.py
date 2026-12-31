import json

results_path = r'C:\Users\ranav\AppData\Local\SUNDAY\eval\phase2_lmstudio_20261230\results.json'
with open(results_path, 'r', errors='replace') as f:
    data = json.load(f)

e2e_metrics = data.get('metrics', {}).get('end_to_end', {})
scores = data.get('scores', {}).get('end_to_end', {})
records = data.get('records', {}).get('end_to_end', [])

print("full_routing metric:", e2e_metrics.get('full_routing'))
print("deterministic_fast_path metric:", e2e_metrics.get('deterministic_fast_path'))
print("task_correct_v2 metric:", e2e_metrics.get('task_correctness_v2'))

# Show sample case scores
print("\nSample case scores:")
for cid in list(scores.keys())[:5]:
    score = scores[cid]
    print(f"  {cid}: routing_correct={score.get('routing_correct')} task_correct_v2={score.get('task_correct_v2')} deterministic_route={score.get('deterministic_route')} model_calls={score.get('model_calls')}")

# Show the reconciliation section
print("\nReconciliation:", data.get('reconciliation', {}))

# Show the task_correct_v2 split by development/held_out
task_v2 = e2e_metrics.get('task_correctness_v2', {})
print(f"\ntask_correct_v2 held_out: {task_v2.get('held_out', {})}")

# Show full_routing held_out
full_routing = e2e_metrics.get('full_routing', {})
print(f"full_routing held_out: {full_routing.get('held_out', {})}")

# Check a specific case record
print("\nFirst few case records:")
for rec in records[:3]:
    print(f"  {rec.get('case')}: state={rec.get('state')} routing_correct={rec.get('routing_correct')} task_correct_v2={rec.get('task_correct_v2')}")

PYEOF