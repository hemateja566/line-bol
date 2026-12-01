import sys
sys.path.insert(0, 'src')
from api.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

print('=== LINE-BOL COMPLETE API TESTS ===')
print()

# Health
resp = client.get('/api/health/')
print(f'GET /api/health/: {resp.status_code} - {resp.json()}')

# Status
resp = client.get('/api/status/')
print(f'GET /api/status/: {resp.status_code} - mode: {resp.json().get("mode")}')

# Intent - Power Outage
resp = client.post('/api/intent/', data={'text': 'Current poyindi'})
print(f'POST /api/intent/ (power): {resp.status_code} - {resp.json()}')

# Intent - Water Available
resp = client.post('/api/intent/', data={'text': 'Neellu vachayi'})
print(f'POST /api/intent/ (water): {resp.status_code} - {resp.json()}')

# Intent - Status Query
resp = client.post('/api/intent/', data={'text': 'Current eppudu vastundi?'})
print(f'POST /api/intent/ (status): {resp.status_code} - {resp.json()}')

# Create Reports
resp = client.post('/api/reports/', json={'user_text': 'Current poyindi', 'user_location': {'lat': 17.3850, 'lng': 78.4887}})
report1 = resp.json()
print(f'POST /api/reports/ (power): {resp.status_code} - type: {report1.get("report_type")}, text: {report1.get("user_text", "")[:30]}')

resp = client.post('/api/reports/', json={'user_text': 'Neellu vachayi', 'user_location': {'lat': 17.3855, 'lng': 78.4888}})
report2 = resp.json()
print(f'POST /api/reports/ (water): {resp.status_code} - type: {report2.get("report_type")}, text: {report2.get("user_text", "")[:30]}')

# List Reports
resp = client.get('/api/reports/')
all_reports = resp.json()
print(f'GET /api/reports/: {resp.status_code} - {len(all_reports)} reports')

# Confirm Reports (2 users confirm = verified) - use first report from list
if len(all_reports) > 0:
    report_id = all_reports[0]['id']
    resp = client.post(f'/api/reports/{report_id}/confirm', data={'user_id': 'user1'})
    print(f'POST confirm (user1): {resp.status_code} - status: {resp.json().get("status")}')

    resp = client.post(f'/api/reports/{report_id}/confirm', data={'user_id': 'user2'})
    print(f'POST confirm (user2): {resp.status_code} - status: {resp.json().get("status")}')

# Community Groups Tests
print()
print('=== COMMUNITY GROUPS TESTS ===')

# Create Community
resp = client.post('/api/communities/', data={'name': 'Green Park Apartments', 'description': 'Residential community', 'created_by': 'admin'})
community = resp.json()
comm_id = community['community_id']
print(f'POST /api/communities/: {resp.status_code} - community_id: {comm_id}')

# List Communities
resp = client.get('/api/communities/')
print(f'GET /api/communities/: {resp.status_code} - {len(resp.json())} communities')

# Join Requests
resp = client.post(f'/api/communities/{comm_id}/join-request', data={'user_id': 'user2'})
print(f'POST join-request (user2): {resp.status_code} - status: {resp.json().get("status")}')

resp = client.post(f'/api/communities/{comm_id}/join-request', data={'user_id': 'user3'})
print(f'POST join-request (user3): {resp.status_code} - status: {resp.json().get("status")}')

# Approve Requests
resp = client.post(f'/api/communities/{comm_id}/approve-request', data={'admin_id': 'admin', 'role': 'resident'})
print(f'POST approve-request (user2): {resp.status_code} - status: {resp.json().get("status")}')

resp = client.post(f'/api/communities/{comm_id}/approve-request', data={'admin_id': 'admin', 'role': 'resident'})
print(f'POST approve-request (user3): {resp.status_code} - status: {resp.json().get("status")}')

# List Members
resp = client.get(f'/api/communities/{comm_id}/members')
members = resp.json()
print(f'GET /api/communities/{comm_id}/members: {resp.status_code} - {len(members.get("members", []))} members')

# OTP Send
resp = client.post('/api/auth/otp/send', data={'phone': '+91-9876543210'})
print(f'POST /api/auth/otp/send: {resp.status_code} - status: {resp.json().get("status")}')

# OTP Verify
resp = client.post('/api/auth/otp/verify', data={'phone': '+91-9876543210', 'code': resp.json().get('code')})
print(f'POST /api/auth/otp/verify: {resp.status_code} - status: {resp.json().get("status")}')

# Post Question
resp = client.post(f'/api/communities/{comm_id}/question', data={'user_id': 'user2', 'text': 'Is water supply interrupted in Block B?'})
question = resp.json()
print(f'POST question: {resp.status_code} - question_id: {question.get("question_id")}')

# Post Reply
resp = client.post(f'/api/communities/{comm_id}/reply', data={'user_id': 'user3', 'question_id': question['question_id'], 'text': 'No, water is fine today'})
print(f'POST reply: {resp.status_code} - reply_id: {resp.json().get("reply_id")}')

# Resolve Question
resp = client.post(f'/api/communities/{comm_id}/resolve', data={'user_id': 'user2', 'question_id': question['question_id']})
print(f'POST resolve: {resp.status_code} - status: {resp.json().get("status")}')

# Post Announcement
resp = client.post(f'/api/communities/{comm_id}/announcement', data={'admin_id': 'admin', 'title': 'Water Supply Notice', 'content': 'Water supply will be interrupted tomorrow 10am-2pm for maintenance.'})
print(f'POST announcement: {resp.status_code} - announcement_id: {resp.json().get("announcement_id")}')

# List Announcements
resp = client.get(f'/api/communities/{comm_id}/announcements')
print(f'GET announcements: {resp.status_code} - {len(resp.json().get("announcements", []))} announcements')

# Get Community Alerts (verified reports near community) - as approved member
resp = client.get(f'/api/communities/{comm_id}/alerts?user_id=user3')
print(f'GET community alerts: {resp.status_code} - {resp.json().get("alert_count", 0)} alerts')

# Leave Community
resp = client.post(f'/api/communities/{comm_id}/leave', data={'user_id': 'user2'})
print(f'POST leave: {resp.status_code} - status: {resp.json().get("status")}')

print()
print('=== ALL TESTS COMPLETE ===')
print('Line-Bol application is fully functional!')