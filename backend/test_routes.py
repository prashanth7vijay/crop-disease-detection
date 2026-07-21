from config import TestingConfig
from app import create_app

app = create_app(TestingConfig)
client = app.test_client()

resp = client.get('/api/health')
print('Status:', resp.status_code)
print(resp.get_json())
print()

resp2 = client.get('/api/predict')  # wrong method -> should hit our HTTPException handler
print('Status (wrong method):', resp2.status_code)
print(resp2.get_json())
print()

resp3 = client.get('/api/auth/profile')  # no auth header -> should 401 via AuthError
print('Status (no auth):', resp3.status_code)
print(resp3.get_json())