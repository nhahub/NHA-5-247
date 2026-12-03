import subprocess, json

src = r'd:\Mustafa\Projects\friend-share\workflows\AGY-03-approval-publishing-with-visual-prompt.json'
out = r'd:\Mustafa\Projects\friend-share\scripts\agy03-import.json'

with open(src, encoding='utf-8') as f:
    wf = json.load(f)

wf['id'] = 'KhZJfDS6TTQLje3k'
with open(out, 'w', encoding='utf-8') as f:
    json.dump([wf], f)

subprocess.run(['docker', 'cp', out, 'n8n:/tmp/agy03-import.json'], check=True)
r = subprocess.run(['docker', 'exec', 'n8n', 'n8n', 'import:workflow', '--input=/tmp/agy03-import.json'], capture_output=True, text=True)
print(r.stdout)
print(r.stderr)

r2 = subprocess.run(['docker', 'exec', 'n8n', 'n8n', 'publish:workflow', '--id=KhZJfDS6TTQLje3k'], capture_output=True, text=True)
print(r2.stdout)
print(r2.stderr)
print("Done")
