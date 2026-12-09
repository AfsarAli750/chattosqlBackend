from typing import TypedDict, Optional, Any

class ChatToSQL(TypedDict, total=False):
    question: str
    schema: str
    dialect: str
    sql_query: str
    query_result: Any
    answer: str
    error: Optional[str]
    feedback: str
    retry_count: int
    max_retries: int