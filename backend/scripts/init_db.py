
from sqlalchemy import inspect
from sqlalchemy.exc import SQLAlchemyError

from app.database import Base, engine
from app.models import Recipe


def init_db():
    try:
        print("Initializing database...")

        Base.metadata.create_all(
            bind=engine,
            checkfirst=True,
        )

        inspector = inspect(engine)

        if not inspector.has_table(Recipe.__tablename__):
            print("Recipe table verification failed.")
            return False

        print("Database initialized successfully!")
        print("Available tables:", inspector.get_table_names())

        return True

    except SQLAlchemyError as error:
        print("Database initialization failed.")
        print(f"Error: {error}")
        return False


if __name__ == "__main__":
    raise SystemExit(0 if init_db() else 1)
