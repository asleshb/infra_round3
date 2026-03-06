import requests
import time
import random

BASE_URL = 'http://127.0.0.1:5000/api'

def simulate_real_time():
    try:
        assets = requests.get(f"{BASE_URL}/assets").json()
    except Exception as e:
        print("Error connecting to backend API. Is Flask running?", e)
        return

    print("Starting sensor simulation...")
    while True:
        for asset in assets:
            usage = random.uniform(0.2, 1.2) * asset['capacity']
            try:
                res = requests.post(f"{BASE_URL}/sensors/data", json={
                    "asset_id": asset['id'],
                    "usage": usage
                })
                print(f"Sent data for {asset['name']}: {usage:.2f} ({res.json().get('status')})")
            except Exception as e:
                print(f"Failed to send data for {asset['name']}: {e}")
        time.sleep(5)
        
if __name__ == '__main__':
    simulate_real_time()
