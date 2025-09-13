from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt

from .config import settings

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


# Demo user store (for assessment). In production use proper user DB + hashing.
_DEMO_USER = {"username": "admin", "password": "admin123"}


def create_access_token(subject: str, expires_minutes: int = settings.jwt_access_token_expires_minutes) -> str:
	expire = datetime.utcnow() + timedelta(minutes=expires_minutes)
	to_encode: Dict[str, Any] = {"sub": subject, "exp": expire}
	return jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def verify_token(token: str) -> str:
	try:
		payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
		username: Optional[str] = payload.get("sub")
		if username is None:
			raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
		return username
	except JWTError:
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")


async def get_current_user(token: str = Depends(oauth2_scheme)) -> str:
	return verify_token(token)


@router.post("/auth/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
	if form_data.username != _DEMO_USER["username"] or form_data.password != _DEMO_USER["password"]:
		raise HTTPException(status_code=400, detail="Incorrect username or password")
	token = create_access_token(subject=form_data.username)
	return {"access_token": token, "token_type": "bearer"}
