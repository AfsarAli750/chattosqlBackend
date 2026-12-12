from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import ArgumentError, SQLAlchemyError


def get_database_schema(database_url: str) -> list[dict]:
    """
    Get the schema of the database.

    Args:
        database_url (str): The URL of the database.

    Returns:
        list[dict]: Database schema information.
    """

    if not database_url:
        raise ValueError("Database URL is required.")

    engine = None
    try:
        engine = create_engine(database_url)

        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        inspector = inspect(engine)

        tables = inspector.get_table_names()

        table_list = []

        for table in tables:

            columns = inspector.get_columns(table)

            data = {
                "table_name": table,
                "columns": [
                    {
                        "name": column["name"],
                        "type": str(column["type"]),
                        "nullable": column["nullable"],
                    }
                    for column in columns
                ],
                "primary_key": inspector.get_pk_constraint(table),
                "foreign_keys": inspector.get_foreign_keys(table),
            }

            table_list.append(data)

        return table_list

    except ArgumentError as e:
        raise ValueError("Invalid database URL format. Please check the URL.") from e
    except SQLAlchemyError as e:
        raise ValueError(
            "Could not connect using this database URL. Check the URL, credentials, "
            "hostname, and port."
        ) from e
    except Exception as e:
        raise ValueError(f"Could not inspect the database schema: {e}") from e

    finally:
        if engine is not None:
            engine.dispose()


