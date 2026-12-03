import subprocess, json, sys

# Read from container
result = subprocess.run(
    ['docker', 'exec', 'n8n', 'cat', '/tmp/agy04.json'],
    capture_output=True, text=True, encoding='utf-8'
)
data = json.loads(result.stdout)

if isinstance(data, list):
    workflows = data
else:
    workflows = [data]

for d in workflows:
    for n in d.get('nodes', []):
        if n.get('type') == 'n8n-nodes-base.emailReadImap':
            n['disabled'] = True
            print(f"Disabled IMAP node: {n.get('name')}")

out_path = r'd:\Mustafa\Projects\friend-share\scripts\agy04-fixed.json'
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(workflows, f)

print(f"Written to {out_path}")
