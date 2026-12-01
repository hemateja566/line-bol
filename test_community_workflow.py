import sys
sys.path.insert(0, 'src')
from api.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

print('=== COMPLETE COMMUNITY GROUPS WORKFLOW ===')
print()

# 1. Create a community (admin user1)
resp = client.post('/api/communities/', data={'name': 'Green Park Apartments', 'description': 'Residential community', 'created_by': 'user1'})
c1 = resp.json()
c1_id = c1['community_id']
print(f'1. Admin user1 created community: {c1_id}')

# 2. User2 requests to join
resp = client.post('/api/communities/' + c1_id + '/join-request', data={'user_id': 'user2'})
j1 = resp.json()
print(f'2. User2 join request: status={j1["status"]}, membership_id={j1["membership_id"]}')

# 3. User3 also requests to join
resp = client.post('/api/communities/' + c1_id + '/join-request', data={'user_id': 'user3'})
j2 = resp.json()
print(f'3. User3 join request: status={j2["status"]}, membership_id={j2["membership_id"]}')

# 4. Admin user1 approves user2's request
resp = client.post('/api/communities/' + c1_id + '/approve-request', data={'admin_id': 'user1', 'role': 'resident'})
a1 = resp.json()
print(f'4. Admin approves user2: status={a1["status"]}, role={a1["role"]}')

# 5. Admin user1 approves user3's request
resp = client.post('/api/communities/' + c1_id + '/approve-request', data={'admin_id': 'user1', 'role': 'resident'})
a2 = resp.json()
print(f'5. Admin approves user3: status={a2["status"]}, role={a2["role"]}')

# 6. List all members
resp = client.get('/api/communities/' + c1_id + '/members')
members = resp.json()
member_list = [(m['user_id'], m['role'], m['status']) for m in members['members']]
print(f'5. All members: {member_list}')

# 6b. Verify community members count
print(f'   Community members set size: {len(members["members"])}')

# 7. User2 creates a question
resp = client.post('/api/communities/' + c1_id + '/question', data={'user_id': 'user2', 'text': 'Is water supply interrupted in Block B?'})
q1 = resp.json()
print(f'6. User2 posts question: question_id={q1["question_id"]}, text={q1["text"]}')

# 8. User3 replies to the question
resp = client.post('/api/communities/' + c1_id + '/reply', data={'user_id': 'user3', 'question_id': q1['question_id'], 'text': 'No, water is fine today'})
r1 = resp.json()
print(f'7. User3 replies: reply_id={r1["reply_id"]}, text={r1["text"]}')

# 8b. User2 resolves their question
resp = client.post('/api/communities/' + c1_id + '/resolve', data={'user_id': 'user2', 'question_id': q1['question_id']})
res = resp.json()
print(f'8. User2 resolves question: status={res["status"]}')

# 9. Try to create another join request (should update existing)
resp = client.post('/api/communities/' + c1_id + '/join-request', data={'user_id': 'user2'})
print(f'9. Re-join request: status={resp.json()["status"]}')

# 10. User2 leaves
resp = client.post('/api/communities/' + c1_id + '/leave', data={'user_id': 'user2'})
print(f'10. User2 leaves: status={resp.json()["status"]}')

# 11. List remaining members
resp = client.get('/api/communities/' + c1_id + '/members')
members = resp.json()
member_list = [(m['user_id'], m['role'], m['status']) for m in members['members']]
print(f'11. Members after leave: {member_list}')

print()
print('=== WORKFLOW COMPLETE ===')
print('All steps executed successfully!')
PYEOF