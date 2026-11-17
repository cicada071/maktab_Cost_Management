from pydantic import BaseModel
from typing import Any
from datetime import datetime

class BaseResponse(BaseModel):
    message : str
    data : Any = None


# ---< User managment >---
class UserData(BaseModel):
    id : int
    name : str

class UserResponse(BaseResponse):
    data : UserData


# ---< Cost managment >---
class CostData(BaseModel):
    id : int
    description: str | None = None
    amount: float

class CostResponse(BaseResponse):
    data : list[CostData] | CostData

