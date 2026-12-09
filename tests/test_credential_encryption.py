import os
import unittest
from unittest.mock import patch

from cryptography.fernet import Fernet

from app.core.credential_encryption import (
    CredentialEncryptionError,
    decrypt_database_url,
    encrypt_database_url,
    is_encrypted_database_url,
)


class CredentialEncryptionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.key = Fernet.generate_key().decode("ascii")
        self.environment = patch.dict(
            os.environ, {"DB_URL_ENCRYPTION_KEY": self.key}
        )
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def test_round_trip_hides_database_url(self) -> None:
        database_url = "postgresql://user:password@db.example/app"

        encrypted = encrypt_database_url(database_url)

        self.assertTrue(is_encrypted_database_url(encrypted))
        self.assertNotIn(database_url, encrypted)
        self.assertNotIn("password", encrypted)
        self.assertEqual(decrypt_database_url(encrypted), database_url)

    def test_legacy_plaintext_value_remains_readable(self) -> None:
        database_url = "sqlite:///./company.db"

        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(is_encrypted_database_url(database_url))
            self.assertEqual(decrypt_database_url(database_url), database_url)

    def test_missing_key_prevents_new_encryption(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(CredentialEncryptionError):
                encrypt_database_url("sqlite:///./company.db")

    def test_invalid_key_prevents_new_encryption(self) -> None:
        with patch.dict(os.environ, {"DB_URL_ENCRYPTION_KEY": "invalid"}):
            with self.assertRaises(CredentialEncryptionError):
                encrypt_database_url("sqlite:///./company.db")

    def test_wrong_key_fails_decryption(self) -> None:
        encrypted = encrypt_database_url("sqlite:///./company.db")

        with patch.dict(
            os.environ, {"DB_URL_ENCRYPTION_KEY": Fernet.generate_key().decode("ascii")}
        ):
            with self.assertRaises(CredentialEncryptionError):
                decrypt_database_url(encrypted)


if __name__ == "__main__":
    unittest.main()
