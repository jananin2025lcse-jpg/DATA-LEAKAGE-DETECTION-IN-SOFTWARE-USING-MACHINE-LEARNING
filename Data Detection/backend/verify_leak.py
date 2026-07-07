import requests
import os

BASE_URL = "http://localhost:5001/api"

def test_leak_detection():
    print("--- Testing Data Leakage Detection ---")
    
    # Login as User 1 (Malar?)
    # or just use any user
    login_res = requests.post(f"{BASE_URL}/auth/login", json={"email": "alice@secure.com", "password": "password123"})
    user_data = login_res.json()
    alice_id = user_data['user']['id']
    
    # Create a file with sensitive data
    with open("secret_keys.txt", "w") as f:
        f.write("System password: 123456\nCredit Card: 4111 2222 3333 4444\nInternal Confidential documents.")
    
    print("[1] Uploading file with sensitive patterns...")
    with open("secret_keys.txt", "rb") as f:
        files = {'file': f}
        data = {'sender_id': alice_id, 'receiver_email': 'bob@secure.com'}
        res = requests.post(f"{BASE_URL}/transfer/upload", files=files, data=data)
        print(f"Status Code: {res.status_code}")
        print(f"Response: {res.json()}")

    os.remove("secret_keys.txt")

if __name__ == "__main__":
    test_leak_detection()
