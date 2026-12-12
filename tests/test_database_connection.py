import os
import unittest
from unittest.mock import MagicMock, patch

os.environ["DATABASE_URL"] = "sqlite://"

from fastapi import HTTPException
from sqlalchemy.exc import OperationalError

from app.core.database import validate_database_connection
from app.routers.query import saveUrl_route
from app.schema.schemas import DB_url


class DatabaseConnectionTests(unittest.TestCase):
    @patch("app.core.database.create_engine")
    def test_valid_connection_executes_check_and_disposes_engine(
        self, create_engine: MagicMock
    ) -> None:
        engine = create_engine.return_value
        connection = engine.connect.return_value.__enter__.return_value

        validate_database_connection("postgresql+psycopg://user:pass@db.example/app")

        connection.execute.assert_called_once()
        engine.dispose.assert_called_once()

    @patch("app.core.database.create_engine")
    def test_connection_failure_returns_clear_url_error(
        self, create_engine: MagicMock
    ) -> None:
        engine = create_engine.return_value
        engine.connect.side_effect = OperationalError(
            "connection failed", {}, Exception("host not found")
        )

        with self.assertRaisesRegex(ValueError, "Could not connect using this database URL"):
            validate_database_connection(
                "postgresql+psycopg://user:pass@invalid.example/app"
            )

        engine.dispose.assert_called_once()

    @patch("app.core.database.create_engine")
    def test_invalid_url_format_returns_clear_url_error(
        self, create_engine: MagicMock
    ) -> None:
        from sqlalchemy.exc import ArgumentError

        create_engine.side_effect = ArgumentError("invalid URL")

        with self.assertRaisesRegex(ValueError, "Could not connect using this database URL"):
            validate_database_connection("not-a-database-url")

    @patch(
        "app.routers.query.validate_database_connection",
        side_effect=ValueError("Could not connect using this database URL."),
    )
    def test_save_route_returns_client_error_for_unreachable_database(
        self, validate_connection: MagicMock
    ) -> None:
        with self.assertRaises(HTTPException) as raised:
            saveUrl_route(
                DB_url(
                    db_url="postgresql+psycopg://user:pass@invalid.example:5432/app",
                    database_name="test",
                ),
                MagicMock(),
                1,
            )

        validate_connection.assert_called_once()
        self.assertEqual(raised.exception.status_code, 400)
        self.assertIn("Could not connect using this database URL", raised.exception.detail)

