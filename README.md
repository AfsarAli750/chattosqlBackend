# Text-to-SQL Backend

A FastAPI service that accepts natural-language questions, generates read-only SQL with a Groq model, validates the SQL with SQLGlot, runs it through SQLAlchemy, and returns the results with an LLM-generated summary. Users register and log in, then save a database connection for their account.

## Requirements

- Python 3.10 or newer
- A Groq API key
- A SQLAlchemy-supported database and its Python driver

Install the project dependencies:

```powershell
python -m pip install -r requirements.txt
```

Install the appropriate database driver as well when using a database other than SQLite.

## Configuration

Create a `.env` file in the project root:

```dotenv
GROQ_API_KEY=your-groq-api-key
DATABASE_URL=sqlite:///./company.db
SECRET_KEY=replace-with-a-long-random-secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DB_URL_ENCRYPTION_KEY=generate-a-fernet-key
```

`DATABASE_URL` is the SQLAlchemy connection URL for the backend's own user/account database. It is required when the app starts. The `/query/database` endpoint separately accepts PostgreSQL, MySQL/MariaDB, SQLite, and SQL Server URLs. The corresponding driver must be installed: PostgreSQL uses `psycopg`, MySQL/MariaDB supports `mysql+pymysql`, SQLite is built in, and SQL Server requires `pyodbc` plus an installed ODBC driver. The endpoint verifies that the supplied URL can connect before saving it.

`DB_URL_ENCRYPTION_KEY` is required to save new database connections. Generate a key with:

```powershell
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Keep the key private, back it up separately, and use the same value across all backend instances. Losing it makes encrypted saved URLs unrecoverable. Existing plaintext rows remain readable until migrated; from this directory, first run a dry run and then apply the migration:

```powershell
python -m app.scripts.migrate_db_url_encryption
python -m app.scripts.migrate_db_url_encryption --apply
```

The dry run does not change the database. The application does not currently run schema migrations or create account tables automatically; provision the account schema before starting the API.

## Run

From this directory, start the API with Uvicorn:

```powershell
python -m uvicorn app.main:app --reload
```

The interactive API documentation is available at `http://127.0.0.1:8000/docs` while the local server is running. For SQLite, the parent directory of the database file must already exist.

## API endpoints

| Method | Path | Purpose | Authentication |
| --- | --- | --- | --- |
| `GET` | `/auth/` | Check that the auth router is responding | No |
| `POST` | `/auth/register` | Create an account | No |
| `POST` | `/auth/login` | Log in and set the `access_token` cookie | No |
| `POST` | `/auth/logout` | Clear the login cookie | No |
| `POST` | `/query/database` | Save a query database URL for the logged-in user | Yes |
| `POST` | `/query/ask` | Ask a question about the saved database | Yes |

Register and login requests use this JSON shape:

```json
{
  "email": "user@example.com",
  "password": "your-password"
}
```

Save a database connection with:

```json
{
  "db_url": "sqlite:///./company.db",
  "database_name": "company"
}
```

Ask a question with:

```json
{
  "question": "How many orders are in the database?",
  "db_id": 1
}
```

The query response includes the question, generated SQL, raw query results, a formatted answer, and any processing error. Query results are limited to the first 500 rows. The API returns errors in FastAPI's standard `detail` field for request, authentication, and saved-connection errors.

## Request flow

1. The service inspects the saved database schema and dialect.
2. Groq generates SQL from the schema and question.
3. SQLGlot parses the generated statement, permits one query expression, and rejects selected unsafe operations.
4. SQLAlchemy executes the query. On generation, validation, or execution errors, the workflow can retry up to two times.
5. Groq formats successful results into a concise answer.

## Security and limitations

- Use read-only credentials for query databases. SQL validation is a guardrail and does not replace database permissions.
- The query database URL is supplied by an authenticated user and the backend connects to it. Restrict which hosts and database types the service can reach before exposing it publicly.
- Login uses an HTTP-only cookie marked `Secure`; browsers require HTTPS to send it. Local plain-HTTP testing may therefore require a development-specific cookie configuration.
- CORS currently allows credentials only from `https://textchattosqlfrontend.vercel.app`; update the allowed origin in `app/main.py` when deploying another frontend.
- Keep `.env` out of source control and use a strong, private `SECRET_KEY`.
- Dependency versions in `requirements.txt` are not pinned. Use a lock file or pin versions before deploying for reproducible installs.

## Project structure

- `app/agent/`: LangGraph workflow, SQL validation, prompts, and state.
- `app/core/`: Security, LLM setup, and database inspection.
- `app/database/`: Account database connection and SQLAlchemy session.
- `app/models/`: User and saved database models.
- `app/reposiratory/`: Authentication and saved database persistence.
- `app/routers/`: FastAPI auth and query endpoints.
- `app/schema/`: Request and response schemas.
- `app/services/`: Query workflow service.
