import json, os, collections

wf_dir = r'd:\Mustafa\Projects\friend-share\workflows'
storage = collections.defaultdict(list)

for f in os.listdir(wf_dir):
    if not f.endswith('.json'):
        continue
    data = json.load(open(os.path.join(wf_dir, f), encoding='utf-8'))
    if isinstance(data, list):
        data = data[0]
    name = data.get('name', f)
    for node in data.get('nodes', []):
        t = node.get('type', '')
        nn = node.get('name', '')
        if 'googleSheets' in t:
            storage['Google Sheets'].append(f"{name} -> {nn}")
        elif 'n8nTrainingCustomerDatastore' in t:
            storage['n8n Datastore'].append(f"{name} -> {nn}")
        elif 'baserow' in t.lower():
            storage['Baserow'].append(f"{name} -> {nn}")
        elif 'airtable' in t.lower():
            storage['Airtable'].append(f"{name} -> {nn}")
        elif 'postgres' in t.lower():
            storage['Postgres'].append(f"{name} -> {nn}")

print("=== Storage nodes found across all workflows ===")
for k, v in storage.items():
    print(f"\n--- {k} ({len(v)} nodes) ---")
    for x in v:
        print(f"  {x}")

if not any(storage.values()):
    print("No external storage nodes found!")
