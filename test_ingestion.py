import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    print(f"Testing Health Check...")
    try:
        r = requests.get(f"{BASE_URL}/")
        assert r.status_code == 200
        print("✅ Health check passed")
    except Exception as e:
        print(f"❌ Health check failed: {e}")

def test_ingestion():
    print(f"\nTesting Ingestion...")
    payload = {
        "source": "client_test",
        "payload": {
            "metric": "clicks",
            "amount": "100",
            "timestamp": "2024-01-01T10:00:00Z"
        }
    }
    r = requests.post(f"{BASE_URL}/api/events/ingest", json=payload)
    if r.status_code == 200:
        print(f"✅ Ingestion passed: {r.json()}")
    else:
        print(f"❌ Ingestion failed: {r.text}")

def test_deduplication():
    print(f"\nTesting Deduplication...")
    payload = {
        "source": "client_test_dedup",
        "payload": {
            "metric": "clicks",
            "amount": "500",
            "timestamp": "2024-01-01T12:00:00Z"
        }
    }
    # First send
    r1 = requests.post(f"{BASE_URL}/api/events/ingest", json=payload)
    print(f"First send: {r1.json()}")
    
    # Second send (should be duplicate)
    r2 = requests.post(f"{BASE_URL}/api/events/ingest", json=payload)
    res = r2.json()
    if res.get("is_duplicate") == True:
        print("✅ Deduplication passed")
    else:
        print(f"❌ Deduplication failed: {res}")

def test_aggregation():
    print(f"\nTesting Aggregation...")
    # Seed some data
    payloads = [
        {"source": "agg_test", "payload": {"metric": "sales", "amount": 100, "timestamp": "2024-02-01"}},
        {"source": "agg_test", "payload": {"metric": "sales", "amount": 200, "timestamp": "2024-02-02"}}
    ]
    for p in payloads:
        requests.post(f"{BASE_URL}/api/events/ingest", json=p)
        
    req = {
        "client_id": "agg_test",
        "metric": "sales"
    }
    r = requests.post(f"{BASE_URL}/api/events/aggregate", json=req)
    data = r.json()
    if data.get("total_amount") == 300.0:
        print(f"✅ Aggregation passed: Total {data.get('total_amount')}")
    else:
        print(f"❌ Aggregation failed: Expected 300.0, got {data.get('total_amount')}")

if __name__ == "__main__":
    # Wait for server to start if running via script
    time.sleep(2) 
    try:
        test_health()
        test_ingestion()
        test_deduplication()
        test_aggregation()
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to backend. Is it running?")
