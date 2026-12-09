import os
import unittest
from unittest.mock import patch

os.environ["DATABASE_URL"] = "sqlite://"

from cryptography.fernet import Fernet
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.credential_encryption import is_encrypted_database_url
from app.database.connection import Base
from app.models.user import UserDb, UserModel
from app.reposiratory.url_rep import get_user_db_url, saveDbUrl
from app.scripts.migrate_db_url_encryption import migrate_saved_database_urls
from app.schema.schemas import DB_url


class SavedDatabaseUrlTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.session = sessionmaker(bind=self.engine)()
        self.session.add(
            UserModel(email="user@example.com", password="hashed-password")
        )
        self.session.commit()
        self.environment = patch.dict(
            os.environ,
            {"DB_URL_ENCRYPTION_KEY": Fernet.generate_key().decode("ascii")},
        )
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def tearDown(self) -> None:
        self.session.close()
        self.engine.dispose()

    def test_saved_urls_are_encrypted_and_retrievable(self) -> None:
        database_url = "postgresql://user:password@db.example/app"

        saved = saveDbUrl(
            DB_url(db_url=database_url, database_name="company"),
            1,
            self.session,
        )

        self.assertTrue(is_encrypted_database_url(saved.db_url))
        self.assertEqual(get_user_db_url(1, saved.id, self.session), database_url)

    def test_duplicate_check_handles_encrypted_rows(self) -> None:
        database_url = "sqlite:///./company.db"
        saveDbUrl(
            DB_url(db_url=database_url, database_name="company"),
            1,
            self.session,
        )

        with self.assertRaisesRegex(ValueError, "already exists"):
            saveDbUrl(
                DB_url(db_url=database_url, database_name="company"),
                1,
                self.session,
            )

    def test_legacy_plaintext_rows_remain_queryable(self) -> None:
        database_url = "sqlite:///./legacy.db"
        legacy_record = UserDb(
            db_url=database_url,
            user_id=1,
            database_name="legacy",
        )
        self.session.add(legacy_record)
        self.session.commit()

        self.assertEqual(
            get_user_db_url(1, legacy_record.id, self.session),
            database_url,
        )

    def test_migration_dry_run_does_not_change_rows(self) -> None:
        legacy_record = UserDb(
            db_url="sqlite:///./legacy.db",
            user_id=1,
            database_name="legacy",
        )
        self.session.add(legacy_record)
        self.session.commit()

        migrated_count = migrate_saved_database_urls(self.session)

        self.assertEqual(migrated_count, 1)
        self.assertEqual(legacy_record.db_url, "sqlite:///./legacy.db")

    def test_migration_apply_encrypts_legacy_rows(self) -> None:
        legacy_record = UserDb(
            db_url="sqlite:///./legacy.db",
            user_id=1,
            database_name="legacy",
        )
        self.session.add(legacy_record)
        self.session.commit()

        migrated_count = migrate_saved_database_urls(self.session, apply=True)

        self.assertEqual(migrated_count, 1)
        self.assertTrue(is_encrypted_database_url(legacy_record.db_url))


if __name__ == "__main__":
    unittest.main()
