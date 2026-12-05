from pydantic import BaseModel
from typing import Any
from datetime import datetime

class BaseResponse(BaseModel):
    message : str
    data : Any = None


# ---< User managment >---
class UserData(BaseModel):
    id : int
    username : str
class UserResponse(BaseResponse):
    data : UserData

class LoginData(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
class LoginResponse(BaseResponse):
    data : LoginData

class AccessTokenData(BaseModel):
    access_token: str
    token_type: str
class AccessTokenResponse(BaseResponse):
    data : AccessTokenData




class TokenData(BaseModel):
    access_token: str
    token_type: str

# ---< Cost managment >---
class CostData(BaseModel):
    id : int
    description: str | None = None
    amount: float
class CostResponse(BaseResponse):
    data : list[CostData] | CostData

