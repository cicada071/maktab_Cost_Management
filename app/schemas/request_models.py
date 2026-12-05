from pydantic import BaseModel, field_validator, Field

# ---< User managment >---
class CreateUser(BaseModel):
    username : str = Field(min_length=4, max_length=12, pattern=r"^[a-zA-Z0-9_]+$")
    password : str = Field(min_length=8, max_length=32, pattern=r"^[a-zA-Z0-9@#*_-]+$")

class loginUser(BaseModel):
    username : str = Field(min_length=4, max_length=12, pattern=r"^[a-zA-Z0-9_]+$")
    password : str = Field(min_length=8, max_length=32, pattern=r"^[a-zA-Z0-9@#*_-]+$")




# ---< Cost managment >---
class CostCreate(BaseModel):
    description : str | None = None
    amount : float

class CostUpdate(BaseModel):
    description: str | None = None
    amount: float | None = None

    @field_validator("amount")
    def validate_amount(cls, value):
        if value is None:
            raise ValueError("Amount cannot be null!")
        return value


