"""
Simple User Authentication API with FastAPI
--------------------------------------------
Features:
  1. POST /register  - Register a new user (password is hashed)
  2. POST /login     - Login and receive a JWT access token
  3. GET  /profile   - Protected route, returns logged-in user's info
  4. GET  /          - Health check

Run with:
    uvicorn main:app --reload
Then open: http://127.0.0.1:8000/docs
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from passlib.context import CryptContext
from pydantic import BaseModel

# ---------------------------------------------------------------------------
# 1. Configuration
# ---------------------------------------------------------------------------
# In a real project, keep SECRET_KEY in an environment variable (.env file)
# and never commit it to git. For this beginner example, a constant is fine.
SECRET_KEY = "change-this-secret-key-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# ---------------------------------------------------------------------------
# 2. App + Password Hashing Setup
# ---------------------------------------------------------------------------
app = FastAPI(title="Auth API", description="Simple JWT Authentication API")

# passlib handles all the bcrypt hashing for us
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2PasswordBearer tells FastAPI where to get the token from
# (the "Authorization: Bearer <token>" header) and which endpoint issues it
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# ---------------------------------------------------------------------------
# 3. In-Memory "Database"
# ---------------------------------------------------------------------------
# For a real app you would use a database (PostgreSQL, SQLite, etc.).
# Here we use a simple dict so the code stays beginner-friendly.
# Data is lost when the server restarts.
users_db: dict[str, dict] = {}  # key = email (lowercase)
next_user_id = 1


# ---------------------------------------------------------------------------
# 4. Pydantic Models (request / response shapes)
# ---------------------------------------------------------------------------
class UserRegister(BaseModel):
    username: str
    email: str
    password: str


class UserOut(BaseModel):
    id: int
    username: str
    email: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------------------------------------------------------------------------
# 5. Helper Functions
# ---------------------------------------------------------------------------
def get_password_hash(password: str) -> str:
    """Hash a plain-text password with bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check a plain-text password against a stored hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token containing the given data."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_user_by_email(email: str) -> Optional[dict]:
    return users_db.get(email.lower())


# ---------------------------------------------------------------------------
# 6. Authentication Dependency
# ---------------------------------------------------------------------------
async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """
    Decode and verify the JWT from the Authorization header.
    If anything is wrong, raise 401 Unauthorized.
    This is what protects routes like /profile.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        # Decode the token and check its signature + expiry
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: Optional[str] = payload.get("sub")
        if email is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception

    user = get_user_by_email(email)
    if user is None:
        raise credentials_exception

    return user


# ---------------------------------------------------------------------------
# 7. Endpoints
# ---------------------------------------------------------------------------
@app.get("/")
def root():
    return {"message": "Auth API is running. Visit /docs to try it out."}


@app.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(user: UserRegister):
    """Register a new user. Password is stored only as a bcrypt hash."""
    global next_user_id

    email_key = user.email.lower()

    # Check for duplicate email
    if email_key in users_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists",
        )

    # Check for duplicate username
    if any(u["username"] == user.username for u in users_db.values()):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this username already exists",
        )

    # Create the user (store hashed password, never plain text)
    new_user = {
        "id": next_user_id,
        "username": user.username,
        "email": user.email,
        "hashed_password": get_password_hash(user.password),
    }
    next_user_id += 1
    users_db[email_key] = new_user

    return {"id": new_user["id"], "username": new_user["username"], "email": new_user["email"]}


@app.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Login with email + password and receive a JWT access token.

    NOTE: OAuth2PasswordRequestForm uses the field name "username",
    but we treat it as the user's EMAIL here (standard FastAPI practice).
    So in Swagger UI / curl, put your email in the "username" field.
    """
    user = get_user_by_email(form_data.username)

    # Same error message whether email or password is wrong
    # (don't reveal which one was incorrect)
    if user is None or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create JWT token with the email as the subject ("sub")
    access_token = create_access_token(data={"sub": user["email"]})
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/profile", response_model=UserOut)
def profile(current_user: dict = Depends(get_current_user)):
    """
    Protected endpoint.
    Only accessible with a valid JWT token:
        Authorization: Bearer <your_token>
    """
    return {
        "id": current_user["id"],
        "username": current_user["username"],
        "email": current_user["email"],
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
