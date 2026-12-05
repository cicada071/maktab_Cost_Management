import jwt
from datetime import datetime, timedelta
from fastapi import HTTPException, status, Depends, Cookie
from fastapi.security import HTTPBearer

from app.database import model
from app.config import settings
from app.database.model import get_db

security = HTTPBearer(auto_error=False)
secret_key = settings.SECRET_KEY
algo = "HS256"


#==> create access token
def create_access_token(user:model.User):
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub":str(user.id),
        "type":"access",
        "exp":expire
    }
    token = jwt.encode(payload, secret_key, algo)
    return token


#==> create refresh token
def create_refresh_token(user:model.User):
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {
        "sub":str(user.id),
        "type":"refresh",
        "exp":expire
    }
    token = jwt.encode(payload, secret_key, algo)
    return token

#==> token decoders
def decode_token(token):
    try:
        payload = jwt.decode(
            token,
            secret_key,
            [algo]
        )

        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token was expired"
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

#==> check token with database and return user obj
def select_user(credentials=Depends(security),
                access_token = Cookie(None),
                db=Depends(get_db)):
    if credentials:
        token = credentials.credentials
    elif access_token:
        token = access_token
    else:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Not authenticated")

    payload = decode_token(token)

    if payload["type"] != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token required"
        )

    user = db.query(model.User).filter(model.User.id == payload["sub"]).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found!"
        )

    return user