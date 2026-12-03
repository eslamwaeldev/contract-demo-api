"""Contract demo API: a deliberately tiny FastAPI app.

The demo branches change this file in different ways (additive, breaking,
breaks-frontend, docs-only) to show what the contract check reports.
"""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Contract Demo API", version="1.0.0")


class UserOut(BaseModel):
    id: int
    name: str
    email: str


class Order(BaseModel):
    id: int
    user_id: int
    total_cents: int
    status: str


USERS = {
    1: UserOut(id=1, name="Ada Lovelace", email="ada@example.com"),
    2: UserOut(id=2, name="Alan Turing", email="alan@example.com"),
}

ORDERS = [
    Order(id=101, user_id=1, total_cents=4999, status="paid"),
    Order(id=102, user_id=2, total_cents=1250, status="shipped"),
]


@app.get("/users/{user_id}", response_model=UserOut, summary="Get a user")
def get_user(user_id: int) -> UserOut:
    """Return one user by id. Responds 404 when the user does not exist."""
    user = USERS.get(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.get("/orders", response_model=list[Order], summary="List orders")
def list_orders() -> list[Order]:
    """Return all orders."""
    return ORDERS
