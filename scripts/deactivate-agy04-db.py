import subprocess, json

# Keep AGY-04 deactivated - set active=0 in DB via sqlite3 inside container
cmd = [
    'docker', 'exec', 'n8n',
    'sqlite3', '/home/node/.n8n/database.sqlite',
    "UPDATE workflow_entity SET active=0 WHERE id='dRsIHnkxygMlvtBs';"
]
r = subprocess.run(cmd, capture_output=True, text=True)
print("stdout:", r.stdout)
print("stderr:", r.stderr)
print("rc:", r.returncode)

# Verify
cmd2 = [
    'docker', 'exec', 'n8n',
    'sqlite3', '/home/node/.n8n/database.sqlite',
    "SELECT id, active, name FROM workflow_entity WHERE id='dRsIHnkxygMlvtBs';"
]
r2 = subprocess.run(cmd2, capture_output=True, text=True)
print("AGY-04 state:", r2.stdout)
