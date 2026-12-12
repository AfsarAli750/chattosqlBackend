
from fastapi import APIRouter, Depends, HTTPException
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
def getDatabase(
    db: Session= Depends(get_db),
    current_user = Depends(get_current_user)
):
    url = getUrl(db, current_user)
    return url
    
@router.post("/database")
def saveUrl_route(
    url: DB_url,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    print("Received database name:", url.database_name)
    print("Received database URL:", "Present" if url.db_url else "Missing")
    print("Current user ID:", current_user)
    try:
        validate_database_connection(url.db_url)
        saved_url = saveDbUrl(
            url,
            current_user,
            db
        )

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
def ask_question(
    data: QueryRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        # 1. Get logged-in user's database URL
        db_url = get_user_db_url(current_user,data.db_id, db)

        # 2. Get question from request
        question = data.question

        # 3. Execute LangGraph
        result = process_question(db_url, question)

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
