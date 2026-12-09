
from sqlalchemy import Column, Integer, String, ForeignKey
from app.database.connection import Base


class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)


class UserDb(Base):
    __tablename__ = "users_db"

    id = Column(Integer, primary_key=True, index=True)
    database_name = Column(String, nullable=False)
    db_url = Column(String, unique=True, nullable=False)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )
