from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'ok'

def test_transactions():
    response = client.get('/api/transactions?limit=5')
    assert response.status_code == 200
    assert 'items' in response.json()

def test_invalid_ticker():
    response = client.get('/api/price-history?ticker=bad%20symbol')
    assert response.status_code == 400
