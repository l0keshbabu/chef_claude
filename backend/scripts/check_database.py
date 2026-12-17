from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError


def check_database():
    try:
        from app.database import engine, DB_NAME

        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT 1")
            ).scalar_one()

            database = connection.execute(
                text("SELECT DATABASE()")
            ).scalar_one()

            user = connection.execute(
                text("SELECT CURRENT_USER()")
            ).scalar_one()

            if result != 1 or database != DB_NAME:
                print("Database verification failed.")
                return False

            print("Database connection successful!")
            print(f"Database: {database}")
            print(f"Connected user: {user}")

        return True

    except RuntimeError as error:
        print(f"Configuration error: {error}")
        return False

    except SQLAlchemyError as error:
        print("Database connection check failed.")
        print(f"Error type: {type(error).__name__}")
        return False


if __name__ == "__main__":
    raise SystemExit(0 if check_database() else 1)