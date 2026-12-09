
from sqlalchemy.orm import Session

from app.schema.schemas import User
from app.models.user import UserModel
from app.core.security import hash_password, verify_password


def register(user: User, db: Session):

    email = user.email
    password = user.password

    if not email:
        raise ValueError("Email is required")

    if not password:
        raise ValueError("Password is required")

    existing_user = db.query(UserModel).filter(
        UserModel.email == email
    ).first()

    if existing_user:
        raise ValueError("Email already exists")

    hash_pass = hash_password(password)

    new_user = UserModel(
        email=email,
        password=hash_pass
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user

    except Exception:
        db.rollback()
        raise


def login(user: User, db: Session):

    existing_user = db.query(UserModel).filter(
        UserModel.email == user.email
    ).first()

    if not existing_user:
        raise ValueError("Invalid email or password")

    if not verify_password(
        user.password,
        existing_user.password
    ):
        raise ValueError("Invalid email or password")

    return existing_user
