from sqlalchemy import text, create_engine


def execute_sql(state, db_url: str):

    try:
        query = state["sql_query"]
        engine = create_engine(db_url)

        if not query:
            raise ValueError("SQL query is empty.")

        # Execute query
        with engine.connect() as connection:

            result = connection.execute(text(query))

            rows = result.mappings().all()

            return {"success": True, "data": [dict(row) for row in rows], "error": None}

    except Exception as e:

        return {"success": False, "data": [], "error": str(e)}
