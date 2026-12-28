
from sqlalchemy import inspect

from app.database import engine
from app.models import Recipe


def check_schema():
    inspector = inspect(engine)
    table_name = Recipe.__tablename__

    # Verify table existence
    assert inspector.has_table(table_name), "Table missing"
    print("Table existence: PASSED")

    # Verify columns
    actual_columns = {
        column["name"]: column
        for column in inspector.get_columns(table_name)
    }

    expected_columns = Recipe.__table__.columns

    assert set(actual_columns) == set(expected_columns.keys())

    for column in expected_columns:
        actual = actual_columns[column.name]

        actual_type = actual["type"].as_generic()
        expected_type = column.type.as_generic()

        assert actual["nullable"] == column.nullable, (
            f"Nullability mismatch: {column.name}"
        )

        assert type(actual_type) is type(expected_type), (
            f"Type mismatch: {column.name}"
        )

        assert getattr(actual_type, "length", None) == getattr(
            expected_type, "length", None
        ), f"Length mismatch: {column.name}"

    print("Column definitions: PASSED")

    # Verify primary key
    primary_key = inspector.get_pk_constraint(table_name)

    assert primary_key["constrained_columns"] == ["id"]
    print("Primary key: PASSED")

    # Verify indexes
    indexes = {
        index["name"]: index["column_names"]
        for index in inspector.get_indexes(table_name)
    }

    assert indexes.get("ix_recipes_created_at_id") == [
        "created_at", "id"
    ]
    print("Composite index: PASSED")

    # Verify CHECK constraint names
    constraints = {
        constraint["name"]
        for constraint in inspector.get_check_constraints(table_name)
    }

    expected_constraints = {
        "ck_recipes_title_not_empty",
        "ck_recipes_cuisine_not_empty",
        "ck_recipes_content_not_empty",
        "ck_recipes_ingredients_array",
    }

    assert expected_constraints.issubset(constraints)
    print("CHECK constraints: PASSED")

    # Verify timestamp default
    default = actual_columns["created_at"]["default"]

    assert default is not None
    assert "utc_timestamp()" in default.lower()
    print("Timestamp default: PASSED")

    print("\nAll database schema checks passed!")


if __name__ == "__main__":
    check_schema()
