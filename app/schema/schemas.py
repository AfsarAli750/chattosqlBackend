
from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class User(BaseModel):
    email: EmailStr
    password: str

class Response(BaseModel):
    success: bool
    answer: dict

class userResponse(BaseModel):
    pass


class DB_url(BaseModel):
    db_url: str
    database_name: str


class QueryRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=5000,
        description="User's natural language question"
    )
    db_id: int