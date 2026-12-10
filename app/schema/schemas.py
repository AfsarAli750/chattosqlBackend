
from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
    field_validator,
)
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


class User(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class Response(BaseModel):
    success: bool
    answer: dict




class DB_url(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    db_url: str = Field(min_length=1)
    database_name: str = Field(min_length=1, max_length=100)

    @field_validator("db_url")
    @classmethod
    def validate_db_url(cls, value: str):

        try:
            url = make_url(value)
        except (ArgumentError, ValueError):
            raise ValueError("Invalid database URL")

        if url.drivername != "postgresql+psycopg":
            raise ValueError(
                "Only PostgreSQL with psycopg driver is allowed"
            )

        if not all([
            url.username,
            url.password,
            url.host,
            url.port,
            url.database
        ]):
            raise ValueError(
                "Username, password, host, port and database are required"
            )

        if not 1 <= url.port <= 65535:
            raise ValueError("Invalid database port")

        return value

    @field_validator("database_name")
    @classmethod
    def validate_database_name(cls, value):
        if not value.strip():
            raise ValueError("Database name cannot be empty")

        return value.strip()


class QueryRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=5000,
        description="User's natural language question"
    )
    db_id: int = Field(gt=0)
