import os
checklist_path = os.path.join('D:\Project Work\sunday', 'docs/audit/20261222_1520/16_MANUAL_GUI_ACCEPTANCE_CHECKLIST.md')
with open(checklist_path, 'r', errors='replace') as f:
    content = f.read()
print(content)