
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, query
from app.models.user import UserModel, UserDb





app = FastAPI(title="Chat_Text-to-SQL API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "https://textchattosqlfrontend.vercel.app",
    "https://textchattosqlfrontend-on2l8l72a-afsar2.vercel.app",
    "http://localhost:3000"
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)




app.include_router(auth.router)
app.include_router(query.router)

