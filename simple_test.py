import requests

print("Testing Flask API at http://localhost:5000")

try:
    response = requests.get("http://localhost:5000/")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("✅ Flask API is working!")
        data = response.json()
        print(f"Response: {data}")
    else:
        print(f"❌ Error: {response.status_code}")
except Exception as e:
    print(f"❌ Connection error: {e}")