
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError , OperationalError

from app.database import sessionLocal
from app.models import Recipe


def check_crud():
    db = sessionLocal()
    recipe_id = None
    test_title = f"Test Recipe {uuid4().hex}"

    try:
        # CREATE
        recipe = Recipe(
            title=test_title,
            cuisine="Indian",
            ingredients=["eggs", "onions", "salt"],
            content="# Egg Curry\n\nCook and serve."
        )

        db.add(recipe)
        db.commit()

        recipe_id = recipe.id
        db.refresh(recipe)

        assert recipe.id is not None
        assert recipe.created_at is not None

        print("Create operation: PASSED")

        # READ by primary key
        db.expunge(recipe)
        saved_recipe = db.get(Recipe, recipe_id)

        assert saved_recipe is not None
        assert saved_recipe.title == test_title
        assert saved_recipe.ingredients == [
            "eggs", "onions", "salt"
        ]

        print("Read by ID: PASSED")

        # READ using filter
        statement = select(Recipe).where(
            Recipe.title == test_title
        )

        recipes = db.scalars(statement).all()

        assert any(item.id == recipe_id for item in recipes)

        print("Read with filter: PASSED")

        # READ using sorting
        statement = select(Recipe).order_by(
            Recipe.created_at.desc(),
            Recipe.id.desc()
        )

        recipes = db.scalars(statement).all()

        keys = [
            (item.created_at, item.id)
            for item in recipes
        ]

        assert keys == sorted(keys, reverse=True)

        print("Read with sorting: PASSED")

        # DELETE
        db.delete(saved_recipe)
        db.commit()

        assert db.get(Recipe, recipe_id) is None

        print("Delete operation: PASSED")

        # Verify CHECK constraints
        invalid_cases = {
            "Empty title": {"title": ""},
            "Empty cuisine": {"cuisine": ""},
            "Empty content": {"content": ""},
            "Invalid ingredients": {
                "ingredients": {"name": "eggs"}
            },
        }

        for name, overrides in invalid_cases.items():
            data = {
                "title": test_title,
                "cuisine": "Indian",
                "ingredients": ["eggs", "salt"],
                "content": "Test content",
            }

            data.update(overrides)

            try:
                db.add(Recipe(**data))
                db.flush()

            except  (IntegrityError, OperationalError) as error:
                db.rollback()

                # MySQL CHECK constraint violation
                if error.orig.args[0] != 3819:
                    raise

                print(f"{name} constraint: PASSED")

            else:
                db.rollback()
                raise AssertionError(
                    f"{name} was incorrectly accepted"
                )

        # Verify session works after rollback
        assert db.get(Recipe, recipe_id) is None

        print("Rollback and session recovery: PASSED")

        print("\nAll ORM operation checks passed!")

    finally:
        try:
            db.rollback()

            # Clean up test data if a test fails
            if recipe_id is not None:
                leftover = db.get(Recipe, recipe_id)

                if leftover is not None:
                    db.delete(leftover)
                    db.commit()
        finally:
            db.close()


if __name__ == "__main__":
    check_crud()
