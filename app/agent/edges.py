
from app.agent.state import ChatToSQL


# =====================================
# CONDITIONAL ROUTING
# =====================================

def after_generation(state: ChatToSQL):

    if state.get("error"):

        if state.get("retry_count", 0) < state.get("max_retries", 2):
            return "retry"

        return "end"

    return "validate"


def after_validation(state: ChatToSQL):

    if state.get("error"):

        if state.get("retry_count", 0) < state.get("max_retries", 2):
            return "retry"

        return "end"

    return "execute"


def after_execution(state: ChatToSQL):

    if state.get("error"):

        if state.get("retry_count", 0) < state.get("max_retries", 2):
            return "retry"

        return "end"

    return "format"
