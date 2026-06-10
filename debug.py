"""
Debug script untuk test login CVAT
Coba berbagai endpoint dan format
"""

import requests
import json

# UBAH 3 INI:
CVAT_URL = "http://172.20.36.178:8080"
USERNAME = "tije123"
PASSWORD = "tije123"

print("=" * 60)
print("🔧 DEBUG CVAT LOGIN")
print("=" * 60)
print(f"\nURL: {CVAT_URL}")
print(f"Username: {USERNAME}")
print(f"Password: {'*' * len(PASSWORD)}\n")

# 1. Test koneksi ke server
print("1️⃣  TEST KONEKSI KE SERVER")
print("-" * 60)
try:
    response = requests.get(f"{CVAT_URL}/api/v1/server/about", timeout=5)
    print(f"✅ Server accessible")
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        about = response.json()
        print(f"   Version: {about.get('version', 'Unknown')}")
except Exception as e:
    print(f"❌ Cannot reach server: {e}")
    print(f"   Check URL: {CVAT_URL}")
    print(f"   Pastikan CVAT sedang berjalan\n")
    exit(1)

# 2. Test berbagai endpoint login
print("\n2️⃣  TEST BERBAGAI ENDPOINT LOGIN")
print("-" * 60)

endpoints = [
    ("/api/auth/login", "Old endpoint"),
    ("/api/v1/auth/login", "V1 endpoint"),
    ("/api/login", "Alternative endpoint"),
]

session = requests.Session()
login_success = False
working_endpoint = None

for endpoint, desc in endpoints:
    url = f"{CVAT_URL}{endpoint}"
    print(f"\nTrying: {url}")
    print(f"Desc: {desc}")
    
    try:
        # Format 1: JSON body
        response = session.post(
            url,
            json={"username": USERNAME, "password": PASSWORD},
            timeout=5
        )
        
        print(f"   Status: {response.status_code}")
        
        if response.status_code in [200, 201]:
            print(f"   ✅ LOGIN BERHASIL!")
            print(f"   Response: {response.text[:200]}")
            login_success = True
            working_endpoint = endpoint
            break
        elif response.status_code == 401:
            print(f"   ❌ Unauthorized (401)")
            print(f"   Response: {response.text[:200]}")
        else:
            print(f"   ⚠️  Other error: {response.text[:200]}")
    
    except Exception as e:
        print(f"   ❌ Error: {e}")

if not login_success:
    print("\n" + "=" * 60)
    print("❌ SEMUA ENDPOINT GAGAL")
    print("=" * 60)
    print("\nKemungkinan penyebab:")
    print("1. ❌ Username/password salah")
    print("2. ❌ CVAT belum setup/empty")
    print("3. ❌ API endpoint berbeda")
    exit(1)

# 3. Test akses API dengan token yang sudah login
print("\n\n3️⃣  TEST AKSES API SETELAH LOGIN")
print("-" * 60)

try:
    # Cek cookies/session
    response = session.get(f"{CVAT_URL}/api/v1/users/me")
    print(f"\nGET /api/v1/users/me")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        user = response.json()
        print(f"✅ API access OK!")
        print(f"   User ID: {user.get('id')}")
        print(f"   Username: {user.get('username')}")
        print(f"   Email: {user.get('email')}")
    else:
        print(f"❌ Cannot access API: {response.status_code}")
        print(f"   Response: {response.text[:200]}")
        
except Exception as e:
    print(f"❌ Error: {e}")

# 4. Test get tasks
print("\n\n4️⃣  TEST GET TASKS")
print("-" * 60)

try:
    response = session.get(f"{CVAT_URL}/api/tasks")
    print(f"\nGET /api/tasks")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        count = len(data.get('results', []))
        print(f"✅ Can fetch tasks!")
        print(f"   Total tasks: {data.get('count', 'Unknown')}")
        print(f"   In this page: {count}")
    else:
        print(f"❌ Cannot fetch tasks: {response.status_code}")
        
except Exception as e:
    print(f"❌ Error: {e}")

# 5. Print summary
print("\n\n" + "=" * 60)
print("📋 SUMMARY")
print("=" * 60)

if login_success:
    print(f"\n✅ Login berhasil!")
    print(f"   Working endpoint: {working_endpoint}")
    print(f"   CVAT URL: {CVAT_URL}")
    print(f"   Username: {USERNAME}")
    print(f"\n💡 Gunakan endpoint ini di script export:")
    print(f'   CVAT_URL = "{CVAT_URL}"')
    print(f'   USERNAME = "{USERNAME}"')
    print(f'   PASSWORD = "..."')
else:
    print(f"\n❌ Login gagal!")
    print(f"\nCara troubleshoot:")
    print(f"1. Double-check username & password")
    print(f"2. Coba login di web browser: {CVAT_URL}")
    print(f"3. Pastikan CVAT berjalan & accessible")
    print(f"4. Cek firewall/network")
    print(f"5. Reset CVAT atau buat user baru")

print("\n" + "=" * 60 + "\n")