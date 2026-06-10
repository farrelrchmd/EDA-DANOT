"""
DEBUG MINIMAL — cek raw response CVAT
"""

import requests
import json

CVAT_URL = "http://172.20.36.178:8080"
USERNAME = "tije123"
PASSWORD = "tije123"   # ← isi password

session = requests.Session()

# ── 1. Cek raw response LOGIN ─────────────────────────────
print("=" * 50)
print("1. RAW RESPONSE LOGIN")
print("=" * 50)
r = session.post(
    f"{CVAT_URL}/api/auth/login",
    json={"username": USERNAME, "password": PASSWORD}
)
print(f"Status : {r.status_code}")
print(f"Type   : {type(r.json())}")
print(f"Content: {json.dumps(r.json(), indent=2)[:500]}")

login_data = r.json()

# Ambil token — coba berbagai kemungkinan format
token = None
if isinstance(login_data, dict):
    token = login_data.get("key") or login_data.get("token") or login_data.get("access")
elif isinstance(login_data, list) and len(login_data) > 0:
    first = login_data[0]
    if isinstance(first, dict):
        token = first.get("key") or first.get("token") or first.get("access")
    else:
        token = str(first)

print(f"\nToken  : {token}")

# ── 2. Cek endpoint annotations dengan task_id dari file ──
print("\n" + "=" * 50)
print("2. TEST ANNOTATIONS")
print("=" * 50)

with open("task_id.txt", encoding="utf-8") as f:
    lines = f.readlines()
task_id = int(lines[1].strip().split("\t")[0])
print(f"Task ID: {task_id}")

headers = {"Authorization": f"Token {token}"} if token else {}

r = session.get(f"{CVAT_URL}/api/tasks/{task_id}/annotations", headers=headers)
print(f"Status : {r.status_code}")
print(f"Type   : {type(r.json())}")
print(f"Content: {json.dumps(r.json(), indent=2)[:1000]}")