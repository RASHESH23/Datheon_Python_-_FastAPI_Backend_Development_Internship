"""
Automated tests for the Auth API.
Run with:  python test_api.py
"""
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

# 1. Register a new user
r = client.post(
    "/register",
    json={"username": "alice", "email": "alice@example.com", "password": "secret123"},
)
assert r.status_code == 201, r.text
assert r.json() == {"id": 1, "username": "alice", "email": "alice@example.com"}
print("✓ Register works")

# 2. Duplicate registration should fail with 400
r = client.post(
    "/register",
    json={"username": "alice2", "email": "alice@example.com", "password": "x"},
)
assert r.status_code == 400, r.text
print("✓ Duplicate email rejected with 400")

# 3. Login with wrong password should fail with 401
r = client.post("/login", data={"username": "alice@example.com", "password": "wrong"})
assert r.status_code == 401, r.text
assert r.json()["detail"] == "Incorrect email or password"
print("✓ Wrong password rejected with 401")

# 4. Login with correct credentials -> JWT token
r = client.post("/login", data={"username": "alice@example.com", "password": "secret123"})
assert r.status_code == 200, r.text
token = r.json()["access_token"]
assert r.json()["token_type"] == "bearer"
print("✓ Login returns JWT token")

# 5. /profile without a token should fail with 401
r = client.get("/profile")
assert r.status_code == 401, r.text
print("✓ /profile without token rejected with 401")

# 6. /profile with an invalid token should fail with 401
r = client.get("/profile", headers={"Authorization": "Bearer invalid-token"})
assert r.status_code == 401, r.text
print("✓ /profile with invalid token rejected with 401")

# 7. /profile with a valid token -> user info
r = client.get("/profile", headers={"Authorization": f"Bearer {token}"})
assert r.status_code == 200, r.text
assert r.json() == {"id": 1, "username": "alice", "email": "alice@example.com"}
print("✓ /profile with valid token returns user info")

print("\n🎉 All tests passed!")
