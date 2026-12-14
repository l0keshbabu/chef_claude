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

Grant the required permissions:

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

The application account is restricted to the `chef_claude` database.

Verify the assigned privileges:

```sql
SHOW GRANTS FOR 'chef_claude_app'@'localhost';
```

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

Application tables will be managed through SQLAlchemy once database integration is implemented.

## 7. Security Guidelines

- Never use the root account as the application's runtime database account.
- Never commit the `.env` file or actual credentials to version control.
- Use strong, unique database passwords.
- Grant only the permissions required by the application.
- Restrict database access to trusted hosts.
- Separate schema migration privileges from runtime privileges in production.

## 8. Current Implementation Status

The MySQL database, application account, privileges and environment configuration are prepared.

Python-to-MySQL connectivity and SQLAlchemy integration will be implemented in the next development stage.