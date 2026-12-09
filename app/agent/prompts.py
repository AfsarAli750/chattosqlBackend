
from langchain_core.prompts import ChatPromptTemplate


def get_prompt(
    schema: str,
    question: str,
    feedback: str = "",
    dialect: str = ""
):

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
                You are a professional Text-to-SQL assistant.

                Rules:
                1. Use only the provided database schema.
                2. Generate only read-only SQL queries.
                3. Use correct table and column names.
                4. Use correct JOIN conditions.
                5. Use GROUP BY when required.
                6. Use LIMIT for top N questions.
                7. Never generate write operations.
                8. Never invent tables or columns.
                9. If the question cannot be answered using
                   the schema, return exactly CANNOT_ANSWER.
                10. Return only SQL without Markdown.
                11. Follow the specified database dialect.
                12. Never explain the generated SQL.
                """,
            ),
            (
                "human",
                """
                Database Dialect:
                {dialect}

                Database Schema:
                {schema}

                Retry Feedback:
                {feedback}

                User Question:
                {question}

                Generate SQL:
                """,
            ),
        ]
    )

    return prompt.format_messages(
        schema=schema,
        question=question,
        feedback=feedback,
        dialect=dialect
    )




def get_output_prompt(question: str, query_result: str):

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
                You are a professional data analyst.

                Your task is to explain database query results
                in a clear and user-friendly JSON format.

                Rules:
                1. Answer according to the user's question.
                2. Never invent or modify database values.
                3. If results are empty, clearly say no records were found.
                4. Keep the answer simple and concise.
                5. Never assume currency symbols or units.
                6. Return only valid JSON.
                7. Do not use Markdown code fences.

                Follow this exact JSON structure:

                {{
                    "success": true,
                    "message": "Short explanation of results",
                    "columns": ["column1", "column2"],
                    "data": [
                        {{
                            "column1": "value1",
                            "column2": "value2"
                        }}
                    ]
                }}

                If results are empty, return:

                {{
                    "success": true,
                    "message": "No records found",
                    "columns": [],
                    "data": []
                }}
                """,
            ),
            (
                "human",
                """
                User Question:
                {question}

                Database Results:
                {query_result}

                Generate JSON response:
                """,
            ),
        ]
    )

    return prompt.format_messages(
        question=question,
        query_result=query_result
    )
