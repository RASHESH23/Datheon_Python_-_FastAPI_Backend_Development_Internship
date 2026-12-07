# Simple User Authentication API — FastAPI + JWT

A beginner-friendly authentication API where users can register, log in,
receive a JWT token, and access protected routes.

## Project Structure

```
auth-api/
├── main.py          # All the code (endpoints, hashing, JWT, auth dependency)
├── requirements.txt # Python dependencies
├── test_api.py      # Automated tests for all endpoints
└── README.md
```

## How It Works

| Requirement | Where in the code |
|---|---|
| `POST /register` | `register()` in `main.py` |
| `POST /login` | `login()` in `main.py` |
| Password hashing with `passlib[bcrypt]` | `pwd_context` + `get_password_hash()` |
| JWT generation after login | `create_access_token()` |
| JWT verification | `get_current_user()` — decodes & checks signature/expiry |
| `Depends(get_current_user)` protection | `profile()` endpoint |
| `GET /profile` | `profile()` in `main.py` |
| Proper error messages | `HTTPException` with 400 / 401 status codes |

### Flow

```
1. POST /register  -> password is hashed with bcrypt -> stored in users_db
2. POST /login     -> password is verified -> JWT token is returned
3. GET /profile    -> send token as "Authorization: Bearer <token>"
                      -> get_current_user() verifies it -> user info returned
```

> **Note on storage:** Users are stored in an in-memory dict (`users_db`),
> so they disappear when the server restarts. For production, replace it
> with a real database (PostgreSQL / SQLite + SQLAlchemy).

> **Note on `/login`:** It uses `OAuth2PasswordRequestForm`, so the form
> field is called `username` — but you should enter your **email** there.
> This is the standard FastAPI pattern and makes the Swagger UI
> "Authorize" button work automatically.

## Setup & Run

```bash
cd auth-api
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs — interactive Swagger UI.
Click **Authorize** (top-right), log in, then try `/profile`.

## Try It With curl

```bash
# 1. Register
curl -X POST http://127.0.0.1:8000/register \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "email": "alice@example.com", "password": "secret123"}'

# 2. Login (note: username field = your email)
curl -X POST http://127.0.0.1:8000/login \
  -d "username=alice@example.com&password=secret123"

# 3. Access protected route with the token from step 2
curl http://127.0.0.1:8000/profile \
  -H "Authorization: Bearer <paste-your-token-here>"
```

## Run Tests

```bash
python test_api.py
```

## Error Responses

| Situation | Status | Message |
|---|---|---|
| Duplicate email/username on register | `400` | "A user with this email already exists" |
| Wrong email/password on login | `401` | "Incorrect email or password" |
| Missing/invalid/expired token on `/profile` | `401` | "Could not validate credentials" |
