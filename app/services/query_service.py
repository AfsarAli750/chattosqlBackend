
from app.agent.graph import build_graph
from app.core.database import (
    get_database_engine,
    get_database_schema,
    get_database_dialect,
)


def process_question(db_url: str, question: str):
    engine = get_database_engine(db_url)

    try:
        # Get user's database information
        dialect = get_database_dialect(engine)
        schema = get_database_schema(engine)

        # Build LangGraph
        graph = build_graph(engine)

        # Initial state for LangGraph
        initial_state = {
            "question": question,
            "schema": schema,
            "dialect": dialect,
            "sql_query": "",
            "query_result": [],
            "error": None,
            "feedback": "",
            "retry_count": 0,
            "max_retries": 2,
        }

        # Execute LangGraph
        result = graph.invoke(initial_state)

        return {
            "question": question,
            "sql_query": result.get("sql_query"),
            "query_result": result.get("query_result", []),
            "answer": result.get("answer"),
            "error": result.get("error"),
        }

    finally:
        # Close database connections
        engine.dispose()
