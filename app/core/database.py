from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import ArgumentError, SQLAlchemyError


def validate_database_connection(db_url: str) -> None:
    engine = None
    try:
        engine = create_engine(db_url, pool_pre_ping=True)
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except (ArgumentError, SQLAlchemyError) as error:
        raise ValueError(
            "Could not connect using this database URL. Check the URL, credentials, "
            "hostname, and port."
        ) from error
    finally:
        if engine is not None:
            engine.dispose()


def get_database_engine(db_url: str):

    engine = create_engine(db_url, pool_pre_ping=True)

    return engine


def get_database_dialect(engine):

    dialect = engine.dialect.name

    dialect_mapping = {
        "postgresql": "postgres",
        "mysql": "mysql",
        "sqlite": "sqlite",
        "mssql": "tsql",
        "oracle": "oracle",
        "duckdb": "duckdb",
    }

    return dialect_mapping.get(dialect, dialect)


def get_database_schema(engine):

    inspector = inspect(engine)

    tables = inspector.get_table_names()

    schema = []

    for table in tables:

        schema.append(f"\nTable: {table}")

        columns = inspector.get_columns(table)

        for column in columns:

            schema.append(f"  Column: {column['name']} " f"({column['type']})")

        foreign_keys = inspector.get_foreign_keys(table)

        for fk in foreign_keys:

            schema.append(
                f"  Foreign Key: {fk['constrained_columns']} "
                f"-> {fk['referred_table']}."
                f"{fk['referred_columns']}"
            )

    return "\n".join(schema)
