import argparse

from sqlalchemy.orm import Session

from app.core.credential_encryption import (
    decrypt_database_url,
    encrypt_database_url,
    is_encrypted_database_url,
)
from app.database.connection import SessionLocal
from app.models.user import UserDb


def migrate_saved_database_urls(db: Session, apply: bool = False) -> int:
    records = db.query(UserDb).all()
    migrated_count = 0

    for record in records:
        if is_encrypted_database_url(record.db_url):
            decrypt_database_url(record.db_url)
            continue

        record.db_url = encrypt_database_url(record.db_url)
        migrated_count += 1

    if apply:
        db.commit()
    else:
        db.rollback()

    return migrated_count


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Encrypt legacy plaintext database URLs in the account database."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Commit the migration. Without this flag, only report the number of rows.",
    )
    args = parser.parse_args()

    db = SessionLocal()
    try:
        migrated_count = migrate_saved_database_urls(db, apply=args.apply)
    finally:
        db.close()

    action = "Encrypted" if args.apply else "Would encrypt"
    print(f"{action} {migrated_count} legacy database URL(s).")


if __name__ == "__main__":
    main()
