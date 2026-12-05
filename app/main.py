import uvicorn
from fastapi import FastAPI, HTTPException, status, Depends, Response, Cookie
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.schemas import request_models, response_models
from app.database.model import get_db, User, Cost
from verify import password, auth
from app.config import settings

app = FastAPI(title="Cont Managment App")


# Register user
@app.post("/users/register",
          status_code=status.HTTP_201_CREATED,
          response_model=response_models.UserResponse)
def create_user(client: request_models.CreateUser,
                db: Session = Depends(get_db)):
    hash_password = password.hash_password(client.password)
    user = User(username=client.username, password=hash_password)
    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "User created successfully.",
        "data": user
    }


# Login user
@app.post("/users/login",
          response_model=response_models.LoginResponse)
def login_user(client: request_models.CreateUser,
               response: Response,
               db: Session = Depends(get_db)):
    user = db.query(User).where(User.username == client.username).first()

    if not user or not password.verify_password(client.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    access_token = auth.create_access_token(user)
    refresh_token = auth.create_refresh_token(user)

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
    )
    return {
        "message": "Logged in successfully.",
        "data": {
            "access_token": auth.create_access_token(user),
            "refresh_token": auth.create_refresh_token(user),
            "token_type": "bearer"
        }
    }


# Refresh token
@app.get("/users/refresh-token",
         response_model=response_models.AccessTokenResponse)
def refresh_user_token(response: Response,
                       credentials=Depends(auth.security),
                       refresh_token=Cookie(None),
                       db: Session = Depends(get_db)):
    if credentials:
        token = credentials.credentials
    elif refresh_token:
        token = refresh_token
    else:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Not authenticated")
    payload = auth.decode_token(token)

    if payload["type"] != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token required"
        )

    user = db.query(User).filter(User.id == payload["sub"]).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found!"
        )

    access_token = auth.create_access_token(user)
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

    return {
        "message": "Token successfully refreshed.",
        "data": {
            "access_token": access_token,
            "token_type": "bearer"
        }
    }


# Create cost
@app.post("/costs",
          status_code=status.HTTP_201_CREATED,
          response_model=response_models.CostResponse)
def create_cost(cost: request_models.CostCreate,
                user=Depends(auth.select_user),
                db: Session = Depends(get_db)):

    instance = Cost(
        user_id=user.id,
        description=cost.description,
        amount=cost.amount
    )

    db.add(instance)
    db.commit()
    db.refresh(instance)

    return {
        "message": "Cost created successfully.",
        "data": instance
    }


# Read user's costs
@app.get("/costs",
         response_model=response_models.CostResponse)
def read_user_costs(cost_id: int | None = None,
                    description: str | None = None,
                    amount: float | None = None,
                    user=Depends(auth.select_user),
                    db: Session = Depends(get_db)):

    query = db.query(Cost).filter(Cost.user_id == user.id)

    if cost_id is not None:
        query = query.filter(Cost.id == cost_id)

    if description is not None:
        query = query.filter(Cost.description.ilike(f"%{description}%"))

    if amount is not None:
        query = query.filter(func.abs(Cost.amount - amount) < 200000)

    result = query.all()

    return {
        "message": "Costs found successfully.",
        "data": result
    }


# Update cost
@app.patch("/costs/{cost_id}",
           response_model=response_models.CostResponse)
def update_cost(cost_id: int,
                cost: request_models.CostUpdate,
                user=Depends(auth.select_user),
                db: Session = Depends(get_db)):

    instance = db.query(Cost).filter(
        Cost.id == cost_id,
        Cost.user_id == user.id
    ).first()

    if instance is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cost not found!"
        )

    values = cost.model_dump(exclude_unset=True)

    if not values:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update."
        )

    for key, value in values.items():
        setattr(instance, key, value)

    db.commit()
    db.refresh(instance)

    return {
        "message": "Successfully updated.",
        "data": instance
    }


# Delete cost
@app.delete("/costs/{cost_id}",
            response_model=response_models.BaseResponse)
def delete_cost(cost_id: int,
                user=Depends(auth.select_user),
                db: Session = Depends(get_db)):

    instance = db.query(Cost).filter(
        Cost.id == cost_id,
        Cost.user_id == user.id
    ).first()

    if instance is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cost not found!"
        )

    db.delete(instance)
    db.commit()

    return {
        "message": "Successfully deleted."
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
