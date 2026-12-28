
from fastapi import APIRouter, Depends, HTTPException
from starlette.concurrency import run_in_threadpool
from sqlalchemy.orm import Session
from app.core.database import validate_database_connection
from app.schema.schemas import DB_url, QueryRequest
from app.database.connection import get_db
from app.core.security import get_current_user
from app.reposiratory.url_rep import get_user_db_url,saveDbUrl, getUrl
from app.services.query_service import process_question

router = APIRouter(
    prefix="/query",
    tags=["LLM Query"]
)

@router.get("/")
async def getDatabase(
    db: Session= Depends(get_db),
    current_user = Depends(get_current_user)
):
    url = await run_in_threadpool(getUrl, db, current_user)
    return url
    
@router.post("/database")
async def saveUrl_route(
    url: DB_url,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    try:
        await run_in_threadpool(validate_database_connection, url.db_url)
        saved_url = await run_in_threadpool(saveDbUrl, url, current_user, db)

        return {
            "message": "Database URL saved successfully",
            "id": saved_url.id
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )



@router.post("/ask")
async def ask_question(
    data: QueryRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        # 1. Get logged-in user's database URL
        db_url = await run_in_threadpool(get_user_db_url, current_user, data.db_id, db)

        # 2. Get question from request
        question = data.question

        # 3. Execute LangGraph
        result = await run_in_threadpool(process_question, db_url, question)

        # 4. Return LangGraph result
        return {
            "message": "Query processed successfully",
            **result
        }

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )
