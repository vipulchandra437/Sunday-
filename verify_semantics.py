import json

results_path = r'C:\Users\ranav\AppData\Local\SUNDAY\eval\phase2_lmstudio_20261230\results.json'
with open(results_path, 'r', errors='replace') as f:
    data = json.load(f)

# Print the top-level structure keys
print("Top-level keys:", list(data.keys()))

# Print the metrics section keys
print("\nMetrics keys:", list(data.get('metrics', {}).keys()) if 'metrics' in data else 'N/A')

# Print the gates section
print("\nGates:", data.get('gates', {}))

# Print the end_to_end metrics subsection
e2e_metrics = data.get('metrics', {}).get('end_to_end', {})
print("\nEnd-to-end metrics keys:", list(e2e_metrics.keys()))

# Print the planner-only metrics subsection
planner_metrics = data.get('metrics', {}).get('planner_only', {})
print("\nPlanner-only metrics keys:", list(planner_metrics.keys()) if planner_metrics else 'N/A')

# Print the dataset section
print("\nDataset:", data.get('dataset', {}))

# Print the model calls section
print("\nModel calls:", data.get('metrics', {}).get('model_calls', {}))
