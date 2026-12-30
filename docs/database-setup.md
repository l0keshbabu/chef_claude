# MySQL Database Setup

This guide explains how to configure the MySQL database for Chef Claude's FastAPI backend.

## 1. Prerequisites

- MySQL Server installed and running
- MySQL Workbench or MySQL command-line client
- Access to a MySQL administrative account

## 2. Create the Database

Connect to MySQL using an administrative account and execute:

```sql
CREATE DATABASE IF NOT EXISTS chef_claude
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

The `utf8mb4` character set supports Unicode text, multilingual recipe content, special characters and emojis.

## 3. Create an Application User

Create a dedicated MySQL account for the backend:

```sql
CREATE USER 'chef_claude_app'@'localhost'
IDENTIFIED BY 'YOUR_STRONG_PASSWORD';
```

Replace `YOUR_STRONG_PASSWORD` with a strong, unique password before executing the query.

The application uses a dedicated account instead of the root account to follow the Principle of Least Privilege.

## 4. Grant Database Privileges

Check the MySQL partial revokes configuration:

```sql
SHOW VARIABLES LIKE 'partial_revokes';
```

If `partial_revokes` is `OFF`, grant the required permissions using an escaped underscore:

```sql
GRANT SELECT, INSERT, DELETE, CREATE
ON `chef\_claude`.*
TO 'chef_claude_app'@'localhost';
```

Escaping the underscore prevents MySQL from interpreting it as a wildcard in database-level privilege assignments.

If `partial_revokes` is `ON`, use the literal database name:

```sql
GRANT SELECT, INSERT, DELETE, CREATE
ON chef_claude.*
TO 'chef_claude_app'@'localhost';
```

| Privilege | Purpose |
|---|---|
| SELECT | Retrieve saved recipes |
| INSERT | Save new recipes |
| DELETE | Remove saved recipes |
| CREATE | Initial table creation during local development |

The application account is intended to have access only to the `chef_claude` database.

The `CREATE` privilege is temporarily required for initial table creation and should be revoked once the database schema is initialized.

Verify the assigned privileges:

```sql
SHOW GRANTS FOR 'chef_claude_app'@'localhost';
```
### 4.1 Runtime Permissions

The application uses a dedicated MySQL account,
`chef_claude_app`, instead of the root account.

During normal application operation, only the following
permissions are required:

| Privilege | Purpose |
|---|---|
| SELECT | Retrieve saved recipes |
| INSERT | Save new recipes |
| DELETE | Remove saved recipes |

The `UPDATE`, `CREATE`, `ALTER` and `DROP` privileges
are not required during normal application operation.

### 4.2 Schema Initialization and Privilege Revocation

The `CREATE` privilege is temporarily granted during
initial database setup.

After the `recipes` table has been created and verified,
revoke the `CREATE` privilege using an administrative account.

If `partial_revokes` is `OFF`:

```sql
REVOKE CREATE
ON `chef\_claude`.*
FROM 'chef_claude_app'@'localhost';
```

If `partial_revokes` is `ON`:

```sql
REVOKE CREATE
ON chef_claude.*
FROM 'chef_claude_app'@'localhost';
```

Verify the final application permissions:

```sql
SHOW GRANTS FOR 'chef_claude_app'@'localhost';
```

The application account should retain only the required
runtime database privileges: `SELECT`, `INSERT` and `DELETE`.

Future schema changes should be performed using an
authorized administrator or a dedicated migration account.

## 5. Configure Environment Variables

Create a `.env` file inside the `backend` directory using `backend/.env.example` as a template.

Configure the following variables:

```dotenv
GROQ_API_KEY=your_groq_api_key

DB_HOST=localhost
DB_PORT=3306
DB_USER=chef_claude_app
DB_PASSWORD=your_database_password
DB_NAME=chef_claude
```

Replace the placeholder values with your actual credentials.

Use the configured MySQL port if it differs from the default port, 3306.

## 6. Verify the Database Connection

Connect to MySQL using the application account through MySQL Workbench or the MySQL command-line client.

Execute:

```sql
SELECT CURRENT_USER();

USE chef_claude;

SELECT DATABASE();

SHOW TABLES;
```

Confirm that:

- The authenticated account is `chef_claude_app@localhost`.
- The `chef_claude` database is accessible.
- The database contains no tables on a fresh installation.

Application tables are defined using SQLAlchemy ORM models
and created through explicit database schema initialization.

On a fresh installation, the database may initially contain
no tables. After schema initialization, the `recipes` table
should be available.

The application account operates with restricted runtime
permissions after schema initialization is complete.

## 7. Security Guidelines

- Never use the root account as the application's runtime database account.
- Never commit the `.env` file or actual credentials to version control.
- Use strong, unique database passwords.
- Grant only the permissions required by the application.
- Restrict database access to trusted hosts.
- Separate schema migration privileges from runtime privileges in production.

## 8. Backend Database Integration

Chef Claude uses SQLAlchemy 2.x and PyMySQL to establish and manage connections between the FastAPI backend and MySQL.

### 8.1 Technology Stack

| Technology | Responsibility |
|---|---|
| MySQL | Relational database management |
| SQLAlchemy | Database connectivity and ORM |
| PyMySQL | Python-to-MySQL database driver |
| python-dotenv | Environment variable management |
| FastAPI | REST API and dependency injection |

### 8.2 Install Backend Dependencies

Navigate to the `backend` directory and activate the virtual environment.

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Verify dependency compatibility:

```bash
python -m pip check
```

### 8.3 Database Architecture

The database infrastructure is organized into the following components:

| Component | Responsibility |
|---|---|
| `DATABASE_URL` | Validated database connection configuration |
| `engine` | Database connectivity and connection pooling |
| `SessionLocal` | Factory for creating independent ORM sessions |
| `Base` | Shared declarative base for ORM models |
| `get_db()` | Database session creation and cleanup |
| `DatabaseSession` | Reusable FastAPI database dependency |

The database configuration is maintained in `app/database.py`, while FastAPI-specific dependency declarations are maintained in `app/dependencies.py`.

### 8.4 Database Connection Flow

```text
FastAPI Endpoint
       |
DatabaseSession Dependency
       |
     get_db()
       |
   SessionLocal
       |
SQLAlchemy Session
       |
SQLAlchemy Engine
       |
 Connection Pool
       |
    PyMySQL
       |
 MySQL Database
```

### 8.5 Connection Pool Configuration

The SQLAlchemy Engine uses the following initial connection pool configuration:

| Parameter | Value | Purpose |
|---|---|---|
| `pool_size` | 5 | Persistent connection pool capacity |
| `max_overflow` | 10 | Additional temporary connections |
| `pool_timeout` | 30 seconds | Maximum wait for an available connection |
| `pool_pre_ping` | True | Verify connection health before use |
| `pool_recycle` | 3600 seconds | Recycle aged connections on checkout |
| `echo` | False | Disable SQL statement logging |

Database connections are established on demand and returned to the connection pool after use.

The configuration supports a maximum of 15 simultaneous checked-out connections per Engine pool.

### 8.6 Session Management

The application uses independent SQLAlchemy ORM sessions for database operations.

The session factory is configured with:

- `autoflush=False`: Disables automatic flushing before ORM queries.
- `expire_on_commit=False`: Preserves loaded object attributes after transaction commits.

Transaction commits and rollbacks are managed explicitly by the application.

### 8.7 FastAPI Dependency Injection

Database-related endpoints can receive a SQLAlchemy Session through the reusable `DatabaseSession` dependency.

The generator-based `get_db()` function manages the session lifecycle:

```python
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
```

This approach provides:

- Request-scoped database sessions.
- Automatic resource cleanup.
- Reduced code duplication.
- Separation of database infrastructure from endpoint logic.
- Improved testability through dependency overriding.

### 8.8 ORM Model Foundation

The application uses SQLAlchemy's modern declarative mapping approach:

```python
class Base(DeclarativeBase):
    pass
```

All application ORM models inherit from this shared Base class.

SQLAlchemy manages model registration, table metadata and mappings between Python classes and database tables.

Physical tables are created explicitly during database schema initialization.

## 9. Database Verification

The backend includes reusable development scripts for verifying database connectivity and ORM infrastructure.

Run the following commands from the `backend` directory with the virtual environment activated.

### 9.1 Database Connectivity Check

```bash
python -m scripts.check_database
```

This script verifies:

- Python-to-MySQL connectivity.
- SQL query execution.
- Selected database.
- Authenticated database account reporting.

Expected output:

```text
Database connection successful!
Database: chef_claude
Connected user: chef_claude_app@localhost
```

Confirm that the reported account matches the intended application account.

### 9.2 ORM Infrastructure Check

```bash
python -m scripts.check_orm
```

This script verifies:

- Declarative Base configuration.
- Independent ORM sessions.
- Session binding to the shared Engine.
- Database query execution.
- Generator-based session management.
- Connection cleanup.

Expected output:

```text
Database session query: PASSED
Declarative base: PASSED
Session factory: PASSED
Dependency lifecycle: PASSED
Connection cleanup: PASSED
All ORM infrastructure checks passed!
```

These scripts provide lightweight development smoke tests without modifying application data or creating database tables.

### 9.3 Database Schema Check

```bash
python -m scripts.check_schema
```

This script verifies:

- Physical table existence.
- Database column names and data types.
- Primary key configuration.
- Database indexes.
- CHECK constraints.
- Timestamp default configuration.
- Consistency between ORM models and the physical database schema.

### 9.4 Database CRUD Check

```bash
python -m scripts.check_crud
```

This script verifies:

- Recipe creation.
- Recipe retrieval by ID.
- Recipe filtering.
- Recipe sorting.
- Recipe deletion.
- Database constraint enforcement.
- Transaction rollback and recovery.

### 9.5 Complete Database Verification

Run the following commands from the `backend` directory
with the virtual environment activated:

```bash
python -m scripts.check_database
python -m scripts.check_orm
python -m scripts.check_schema
python -m scripts.check_crud
```

Together, these scripts verify database connectivity,
ORM infrastructure, physical table structure, database
operations, constraint enforcement and transaction recovery.

The connectivity, ORM and schema checks are non-destructive.

The CRUD verification script performs database write
operations using test data and should be executed against
a development or test database.

## 10. Current Implementation Status

### Completed

- [x] MySQL database creation
- [x] Dedicated application account
- [x] Database privilege configuration
- [x] Environment variable configuration
- [x] SQLAlchemy and PyMySQL installation
- [x] Database connection URL and validation
- [x] SQLAlchemy Engine and connection pooling
- [x] Python-to-MySQL connectivity
- [x] ORM session factory
- [x] Declarative Base configuration
- [x] FastAPI dependency injection
- [x] Database connectivity verification
- [x] ORM infrastructure verification
- [x] Recipe ORM model
- [x] Database table initialization
- [x] Database constraints and indexes
- [x] Database schema verification
- [x] Recipe database operations
- [x] Transaction rollback and recovery verification
- [x] Database CRUD verification
- [x] Runtime database permission restriction

### Upcoming

- [ ] Structured AI recipe responses
- [ ] Save Recipe API
- [ ] Retrieve Recipes APIs
- [ ] Delete Recipe API
- [ ] Frontend saved recipes integration

The database infrastructure, ORM models, physical schema
and database operations are implemented and verified.

The database layer is ready for integration with the
Saved Recipes REST API endpoints.