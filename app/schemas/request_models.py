from pydantic import BaseModel, field_validator

# ---< User managment >---
class CreateUser(BaseModel):
    name : str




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


