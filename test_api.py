import sys
sys.path.insert(0, 'src')
from api.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

print('=== API Endpoint Tests ===')

# Health
resp = client.get('/api/health/')
print(f'GET /api/health/: {resp.status_code} - {resp.json()}')

# Create reports
resp = client.post('/api/reports/', json={'user_text': 'Current poyindi', 'user_location': {'lat': 17.3850, 'lng': 78.4887}})
result = resp.json()
print(f'POST /api/reports (power): {resp.status_code} - report_type={result["report_type"]}')

resp = client.post('/api/reports/', json={'user_text': 'Neellu vachayi', 'user_location': {'lat': 17.3851, 'lng': 78.4888}})
result = resp.json()
print(f'POST /api/reports (water): {resp.status_code} - report_type={result["report_type"]}')

# Intent classification
resp = client.post('/api/intent/', data={'text': 'Current poyindi'})
print(f'POST /api/intent (power): {resp.status_code} - {resp.json()}')

resp = client.post('/api/intent/', data={'text': 'Neellu vachayi'})
print(f'POST /api/intent (water): {resp.status_code} - {resp.json()}')

resp = client.post('/api/intent/', data={'text': 'Current eppudu vastundi?'})
print(f'POST /api/intent (status): {resp.status_code} - {resp.json()}')

# Confirm reports
report_id = client.post('/api/reports/', json={'user_text': 'Current poyindi'}).json()['id']
resp = client.post(f'/api/reports/{report_id}/confirm', data={'user_id': 'user1'})
result = resp.json()
print(f'POST /api/reports/{{id}}/confirm (1st): {resp.status_code} - status={result["status"]}')

resp = client.post(f'/api/reports/{report_id}/confirm', data={'user_id': 'user2'})
result = resp.json()
print(f'POST /api/reports/{{id}}/confirm (2nd): {resp.status_code} - status={result["status"]}')

# List reports
resp = client.get('/api/reports/')
print(f'GET /api/reports/: {resp.status_code} - {len(resp.json())} reports')

print('\n=== All API Tests Complete ===')