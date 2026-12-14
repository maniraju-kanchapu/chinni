import os

import pytest
import requests


BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "").rstrip("/")


@pytest.mark.skipif(not BASE_URL, reason="REACT_APP_BACKEND_URL is not configured")
def test_status_create_and_list_persisted_record():
    client = requests.Session()
    payload = {"client_name": "TEST_cinematic_memories"}

    created = client.post(f"{BASE_URL}/api/status", json=payload, timeout=15)
    assert created.status_code == 200, created.text
    record = created.json()
    assert isinstance(record.get("id"), str)
    assert record["client_name"] == payload["client_name"]
    assert isinstance(record.get("timestamp"), str)

    listed = client.get(f"{BASE_URL}/api/status?limit=100", timeout=15)
    assert listed.status_code == 200, listed.text
    records = listed.json()
    assert any(item.get("id") == record["id"] and item.get("client_name") == payload["client_name"] for item in records)