import subprocess, json

src = r'd:\Mustafa\Projects\friend-share\workflows\wf3-visual-creator-and-publishing.json'
out = r'd:\Mustafa\Projects\friend-share\scripts\wf3-import.json'

with open(src, encoding='utf-8') as f:
    wf = json.load(f)

wf['id'] = 'WF3VisualCreator'
with open(out, 'w', encoding='utf-8') as f:
    json.dump([wf], f)

# Copy into container
subprocess.run(['docker', 'cp', out, 'n8n:/tmp/wf3-import.json'], check=True)

# Import
r = subprocess.run(
    ['docker', 'exec', 'n8n', 'n8n', 'import:workflow', '--input=/tmp/wf3-import.json'],
    capture_output=True, text=True
)
print(r.stdout)
print(r.stderr)
print("rc:", r.returncode)
