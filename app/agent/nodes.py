import re
import sqlglot

from sqlglot import exp
from sqlglot.errors import ParseError

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.agent.prompts import get_prompt, get_output_prompt
from app.core.llm import get_llm
from app.agent.state import ChatToSQL

# =====================================
# NODE 1: GENERATE SQL QUERY
# =====================================


def get_sql_query(state: ChatToSQL) -> dict:

    try:
        question = state["question"]
        schema = state["schema"]
        dialect = state["dialect"]
        feedback = state.get("feedback", "")

        messages = get_prompt(
            schema=schema, question=question, feedback=feedback, dialect=dialect
        )

        llm = get_llm()

        response = llm.invoke(messages)

        sql_query = response.content.strip()

        # Remove Markdown fences
        sql_query = re.sub(
            r"^```(?:sql)?\s*|\s*```$", "", sql_query, flags=re.IGNORECASE
        ).strip()

        if not sql_query:
            raise ValueError("LLM returned an empty response")

        if sql_query.upper() == "CANNOT_ANSWER":
            return {
                "sql_query": "",
                "error": "Question cannot be answered using the schema",
                "feedback": "",
            }

        return {"sql_query": sql_query, "error": None, "feedback": ""}

    except Exception as e:
        return {"sql_query": "", "error": str(e)}


# =====================================
# NODE 2: VALIDATE SQL QUERY
# =====================================


def validate_sql(state: ChatToSQL) -> dict:

    sql_query = state["sql_query"].strip()

    dialect = state["dialect"]

    if not sql_query:

        return {"error": "SQL query is empty"}

    try:

        statements = sqlglot.parse(sql_query, read=dialect)

        # Check multiple statements
        if len(statements) != 1:

            return {"error": "Multiple SQL statements are not allowed"}

        statement = statements[0]

        # Only SELECT / UNION / other query expressions
        if not isinstance(statement, exp.Query):

            return {"error": "Only SELECT queries are allowed"}

        # Forbidden AST node types
        forbidden = {
            "insert",
            "update",
            "delete",
            "drop",
            "alter",
            "create",
            "truncate",
            "merge",
            "command",
            "copy",
            "grant",
            "revoke",
            "into",
            "lock",
        }

        for node in statement.walk():

            if node.key in forbidden:

                return {
                    "error": (f"Unsafe SQL operation detected: " f"{node.key.upper()}")
                }

        return {"error": None}

    except ParseError as e:

        return {"error": f"Invalid SQL syntax: {str(e)}"}


# =====================================
# NODE 3: EXECUTE SQL QUERY
# =====================================


def execute_sql(state: ChatToSQL, engine) -> dict:

    try:

        sql_query = state["sql_query"]

        MAX_ROWS = 500

        with engine.connect() as connection:

            result = connection.execute(text(sql_query))

            rows = result.mappings().fetchmany(MAX_ROWS)

            query_result = [dict(row) for row in rows]

        return {"query_result": query_result, "error": None}

    except SQLAlchemyError as e:

        return {"query_result": [], "error": str(e)}


# =====================================
# NODE 4: PREPARE SQL RETRY
# =====================================


def retry_sql(state: ChatToSQL) -> dict:

    error = state.get("error", "Unknown SQL error")

    previous_sql = state.get("sql_query", "")

    feedback = f"""
    Your previous SQL query was:

    {previous_sql}

    It failed with this error:

    {error}

    Please correct the SQL query.
    """

    return {
        "feedback": feedback,
        "retry_count": state.get("retry_count", 0) + 1,
        "sql_query": "",
        "query_result": [],
    }



# =====================================
# NODE 5: format answer
# =====================================


def format_answer(state: ChatToSQL) -> dict:

    try:
        question = state["question"]
        query_result = state.get("query_result", [])

        messages = get_output_prompt(
            question=question,
            query_result=str(query_result)
        )

        llm = get_llm()
        response = llm.invoke(messages)

        return {
            "answer": response.content.strip(),
            "error": None
        }

    except Exception as e:
        return {
            "answer": "",
            "error": str(e)
        }