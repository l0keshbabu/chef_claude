from sqlalchemy import text
from sqlalchemy.orm import DeclarativeBase, Session

from app.database import Base, sessionLocal, engine, get_db


def check_orm():
    # Verify declarative base
    assert issubclass(Base, DeclarativeBase)

    # Verify independent sessions
    with sessionLocal() as session1, sessionLocal() as session2:
        assert isinstance(session1, Session)
        assert session1 is not session2
        assert session1.bind is engine
        assert session2.bind is engine

    # Verify database dependency
    initial_connections = engine.pool.checkedout()
    generator = get_db()

    try:
        db = next(generator)

        assert isinstance(db, Session)

        result = db.execute(
            text("SELECT 1")
        ).scalar_one()

        assert result == 1

        print("Database session query: PASSED")

    finally:
        generator.close()

    # Verify connection cleanup
    assert engine.pool.checkedout() == initial_connections

    print("Declarative base: PASSED")
    print("Session factory: PASSED")
    print("Dependency lifecycle: PASSED")
    print("Connection cleanup: PASSED")
    print("All ORM infrastructure checks passed!")


if __name__ == "__main__":
    check_orm()