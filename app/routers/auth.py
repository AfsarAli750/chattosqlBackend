
from fastapi import APIRouter, Depends, HTTPException, Response
from starlette.concurrency import run_in_threadpool
from sqlalchemy.orm import Session

from app.schema.schemas import User
from app.reposiratory.auth_rep import (
    register as register_user,
    login as login_user
)
from app.database.connection import get_db
from app.core.security import create_access_token

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.get("/")
async def auth_home():
    return {"message": "Auth router working"}


@router.post("/register")
async def register_route(
    user: User,
    db: Session = Depends(get_db)
):
    try:
        new_user = await run_in_threadpool(register_user, user, db)

        return {
            "message": "User registered successfully",
            "user_id": new_user.id,
            "email": new_user.email
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.post("/login")
async def login_route(
    user_data: User,
    response: Response,
    db: Session = Depends(get_db)
):
    try:
        authenticated_user = await run_in_threadpool(login_user, user_data, db)

        token = create_access_token({
            "sub": str(authenticated_user.id)
        })

        response.set_cookie(
            key="access_token",
            value=token,
            httponly=True,
            secure=True,
            samesite="none",
            max_age=1800
        )

        return {
            "message": "Login successful",
            "user": {
                "id": authenticated_user.id,
                "email": authenticated_user.email
            }
        }

    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )



@router.post("/logout")
async def logout_route(response: Response):
    response.delete_cookie(
        key="access_token",
        httponly=True,
        secure=True,
        samesite="none",
        path="/"
    )

    return {
        "message": "Logout successful"
    }
