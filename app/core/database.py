from sqlalchemy import create_engine, inspect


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
