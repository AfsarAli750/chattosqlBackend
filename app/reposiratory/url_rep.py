
from sqlalchemy.orm import Session
from app.schema.schemas import DB_url
from app.models.user import UserDb
from app.core.credential_encryption import (
    decrypt_database_url,
    encrypt_database_url,
)

def getUrl(db: Session, user_id: int):
    urls = db.query(UserDb).filter(
        UserDb.user_id == user_id
    ).all()

    return [
        {
            "id": database.id,
            "name": database.database_name
        }
        for database in urls
    ]


def saveDbUrl(data: DB_url, user_id: int, db: Session):

    existing_urls = db.query(UserDb.db_url).filter(
        UserDb.user_id == user_id
    ).all()

    if any(
        decrypt_database_url(stored_url) == data.db_url
        for (stored_url,) in existing_urls
    ):
        raise ValueError("Database URL already exists")

    new_url = UserDb(
        db_url=encrypt_database_url(data.db_url),
        user_id=user_id,
        database_name= data.database_name
    )

    try:
        db.add(new_url)
        db.commit()
        db.refresh(new_url)

        return new_url

    except Exception:
        db.rollback()
        raise



def get_user_db_url(user_id: int, db_id: int, db: Session):

    user_db = db.query(UserDb).filter(
        UserDb.user_id == user_id,
        UserDb.id == db_id
    ).first()

    if not user_db:
        raise ValueError("Database connection not found")

    return decrypt_database_url(user_db.db_url)