import json

path = r'd:\Mustafa\Projects\friend-share\workflows\AGY-03-approval-publishing.json'
with open(path, encoding='utf-8') as f:
    wf = json.load(f)

for node in wf['nodes']:
    if node.get('name') == 'Prepare Approval Message':
        js = node['parameters']['jsCode']
        js = js.replace(
            "const approvalUrl = rawUrl.replace('localhost:5678','localhost:5679').replace(':5678',':5679');",
            "const approvalUrl = rawUrl;"
        )
        node['parameters']['jsCode'] = js
        print("Updated Prepare Approval Message node successfully!")

with open(path, 'w', encoding='utf-8') as f:
    json.dump(wf, f, indent=2)

print("Saved AGY-03 workflow!")
