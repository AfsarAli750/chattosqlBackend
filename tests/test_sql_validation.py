import os
import unittest

os.environ["DATABASE_URL"] = "sqlite://"

from app.agent.nodes import validate_sql


class SqlValidationTests(unittest.TestCase):
    def validate(self, sql_query: str) -> str | None:
        return validate_sql({"sql_query": sql_query, "dialect": "sqlite"})["error"]

    def test_select_query_is_allowed(self) -> None:
        self.assertIsNone(self.validate("SELECT name FROM customers"))

    def test_mutation_and_command_queries_are_rejected(self) -> None:
        for sql_query in (
            "UPDATE customers SET name = 'changed'",
            "DROP TABLE customers",
            "PRAGMA table_info(customers)",
        ):
            with self.subTest(sql_query=sql_query):
                self.assertIsNotNone(self.validate(sql_query))

    def test_multiple_statements_are_rejected(self) -> None:
        error = self.validate("SELECT 1; SELECT 2")

        self.assertEqual(error, "Multiple SQL statements are not allowed")


if __name__ == "__main__":
    unittest.main()
