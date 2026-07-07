import requests
import os
import time

BASE_URL = "http://localhost:5001/api"

def test_leakage_system():
    print("--- Starting Data Leakage Detection Execution ---")
    
    # 1. Register Users
    print("\n[1] Registering users...")
    u1 = {"username": "Alice Sender", "email": "alice@secure.com", "password": "password123"}
    u2 = {"username": "Bob Receiver", "email": "bob@secure.com", "password": "password123"}
    
    requests.post(f"{BASE_URL}/auth/register", json=u1)
    requests.post(f"{BASE_URL}/auth/register", json=u2)
    
    # 2. Login
    print("[2] Logging in as Alice...")
    login_res = requests.post(f"{BASE_URL}/auth/login", json={"email": "alice@secure.com", "password": "password123"})
    alice_data = login_res.json()
    alice_id = alice_data['user']['id']
    
    # 3. Normal Transfer
    print("\n[3] Executing Normal Transfer...")
    with open("test_normal.txt", "w") as f:
        f.write("This is a normal sensitive document for Bob.")
    
    with open("test_normal.txt", "rb") as f:
        files = {'file': f}
        data = {'sender_id': alice_id, 'receiver_email': 'bob@secure.com'}
        res = requests.post(f"{BASE_URL}/transfer/upload", files=files, data=data)
        print(f"Result: {res.status_code} - {res.json()}")

    # 4. Leakage Simulation (High Frequency / Large for AI)
    print("\n[4] Executing AI Leakage Simulation (High Frequency)...")
    # We need to send multiple files to increase transfer_freq (> 10)
    for i in range(10):
        with open(f"test_leak_part_{i}.txt", "w") as f:
            f.write("Sensitive data block " + str(i))
        with open(f"test_leak_part_{i}.txt", "rb") as f:
            files = {'file': f}
            data = {'sender_id': alice_id, 'receiver_email': 'bob@secure.com'}
            res = requests.post(f"{BASE_URL}/transfer/upload", files=files, data=data)
            # We don't print every success, just the final attempts
            if res.status_code != 200:
                print(f"Transfer {1+i} result: {res.status_code} - {res.json()}")
        os.remove(f"test_leak_part_{i}.txt")
    
    # Now try a slightly larger one that should trigger the AI (freq is now 11+)
    print("\n[5] Final AI classification check...")
    with open("test_suspect.dat", "wb") as f:
        f.write(os.urandom(800 * 1024)) # 800KB (below 1MB limit)
    
    with open("test_suspect.dat", "rb") as f:
        files = {'file': f}
        data = {'sender_id': alice_id, 'receiver_email': 'bob@secure.com'}
        res = requests.post(f"{BASE_URL}/transfer/upload", files=files, data=data)
        print(f"Result: {res.status_code} - {res.json()}")

    # 6. Check Logs
    print("\n[6] Fetching Security Audit Logs...")
    logs_res = requests.get(f"{BASE_URL}/admin/logs")
    logs = logs_res.json()
    for log in logs[:10]:
        print(f"[{log['type'].upper()}] ({log['severity']}): {log['desc']}")

    # Cleanup
    os.remove("test_normal.txt")
    if os.path.exists("test_large.dat"): os.remove("test_large.dat")
    if os.path.exists("test_suspect.dat"): os.remove("test_suspect.dat")

if __name__ == "__main__":
    # Wait for server to be fully ready if needed
    time.sleep(2)
    test_leakage_system()
