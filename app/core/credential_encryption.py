import os

from cryptography.fernet import Fernet, InvalidToken


_ENCRYPTED_URL_PREFIX = "fernet:v1:"


class CredentialEncryptionError(RuntimeError):
    pass


def is_encrypted_database_url(value: str) -> bool:
    return value.startswith(_ENCRYPTED_URL_PREFIX)


def _get_fernet() -> Fernet:
    key = os.getenv("DB_URL_ENCRYPTION_KEY")
    if not key:
        raise CredentialEncryptionError(
            "DB_URL_ENCRYPTION_KEY is required to encrypt saved database URLs"
        )

    try:
        return Fernet(key.encode("ascii"))
    except (UnicodeEncodeError, ValueError) as error:
        raise CredentialEncryptionError(
            "DB_URL_ENCRYPTION_KEY must be a valid Fernet key"
        ) from error


def encrypt_database_url(database_url: str) -> str:
    if not database_url.strip():
        raise ValueError("Database URL must not be empty")

    encrypted_value = _get_fernet().encrypt(database_url.encode("utf-8")).decode("ascii")
    return f"{_ENCRYPTED_URL_PREFIX}{encrypted_value}"


def decrypt_database_url(stored_value: str) -> str:
    if not is_encrypted_database_url(stored_value):
        return stored_value

    encrypted_value = stored_value[len(_ENCRYPTED_URL_PREFIX) :]
    try:
        return _get_fernet().decrypt(encrypted_value.encode("ascii")).decode("utf-8")
    except (InvalidToken, UnicodeDecodeError, UnicodeEncodeError) as error:
        raise CredentialEncryptionError(
            "Could not decrypt saved database URL; verify DB_URL_ENCRYPTION_KEY"
        ) from error
