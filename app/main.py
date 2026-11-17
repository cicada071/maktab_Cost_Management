import uvicorn
from fastapi import FastAPI, HTTPException, status, Depends
from sqlalchemy import func, update
from sqlalchemy.orm import Session

from app.schemas import request_models, response_models
from database.model import get_db, User, Cost

app = FastAPI(title="Cont Managment App")


# Register user
@app.post("/users/register",
          status_code=status.HTTP_201_CREATED,
          response_model=response_models.UserResponse)
def create_user(client: request_models.CreateUser,
                db: Session = Depends(get_db)):
    user = User(name=client.name)
    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "User created successfully.",
        "data": user
    }


# Create cost
@app.post("/users/{user_id}/costs",
          status_code=status.HTTP_201_CREATED,
          response_model=response_models.CostResponse)
def create_cost(cost: request_models.CostCreate,
                user_id: int,
                db: Session = Depends(get_db)):
    user = db.query(User).where(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    instance = Cost(
        user_id=user_id,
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
@app.get("/users/{user_id}/costs",
         response_model=response_models.CostResponse)
def read_user_costs(user_id: int,
                    cost_id: int | None = None,
                    db: Session = Depends(get_db)):
    user = db.query(User).where(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    result = user.costs

    if cost_id is not None:
        result = db.query(Cost).where(
            Cost.user_id == user_id,
            Cost.id == cost_id
        ).first()

    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No such cost"
        )

    return {
        "message": "Cost found successfully.",
        "data": result
    }


# Search costs
@app.get("/costs",
         response_model=response_models.CostResponse)
def search_costs(user_id: int | None = None,
                 cost_id: int | None = None,
                 description: str | None = None,
                 amount: float | None = None,
                 db: Session = Depends(get_db)):

    filters = []

    if user_id is not None:
        filters.append(Cost.user_id == user_id)

    if cost_id is not None:
        filters.append(Cost.id == cost_id)

    if description is not None:
        filters.append(Cost.description.ilike(f"%{description}%"))

    if amount is not None:
        filters.append(func.abs(Cost.amount - amount) < 200000)

    result = db.query(Cost).where(*filters).all()

    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No such cost"
        )

    return {
        "message": "Cost found successfully.",
        "data": result
    }


# Update cost
@app.patch("/costs/{cost_id}",
           response_model=response_models.CostResponse)
def update_cost(cost_id: int,
                cost: request_models.CostUpdate,
                db: Session = Depends(get_db)):

    instance = db.get(Cost, cost_id)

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

    db.execute(
        update(Cost)
        .where(Cost.id == cost_id)
        .values(values)
    )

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
                db: Session = Depends(get_db)):

    instance = db.get(Cost, cost_id)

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
