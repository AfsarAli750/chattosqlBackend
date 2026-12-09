
from langgraph.graph import StateGraph, START, END

from app.agent.state import ChatToSQL

from app.agent.nodes import (
    get_sql_query,
    validate_sql,
    execute_sql,
    retry_sql,
    format_answer
)

from app.agent.edges import (
    after_generation,
    after_validation,
    after_execution,
)


# =====================================
# BUILD GRAPH
# =====================================

def build_graph(engine):

    workflow = StateGraph(ChatToSQL)

    # Register nodes
    workflow.add_node("get_sql_query", get_sql_query)

    workflow.add_node("validate_sql", validate_sql)

    workflow.add_node(
        "execute_sql",
        lambda state: execute_sql(state, engine)
    )

    workflow.add_node("retry_sql", retry_sql)
    workflow.add_node("format_answer", format_answer)


    # Starting point
    workflow.add_edge(START, "get_sql_query")


    # Generation routing
    workflow.add_conditional_edges(
        "get_sql_query",
        after_generation,
        {
            "validate": "validate_sql",
            "retry": "retry_sql",
            "end": END
        }
    )


    # Validation routing
    workflow.add_conditional_edges(
        "validate_sql",
        after_validation,
        {
            "execute": "execute_sql",
            "retry": "retry_sql",
            "end": END
        }
    )

    # Execution routing
    workflow.add_conditional_edges(
    "execute_sql",
    after_execution,
    {
        "retry": "retry_sql",
        "format": "format_answer",
        "end": END
    }
)
    # Format answer -> END
    workflow.add_edge("format_answer", END)


    # Retry -> Generate SQL again
    workflow.add_edge("retry_sql", "get_sql_query")


    # Compile graph
    app = workflow.compile()

    return app
