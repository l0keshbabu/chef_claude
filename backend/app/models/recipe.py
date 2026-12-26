from datetime import datetime

from sqlalchemy import Integer, String, JSON, Text, DateTime, text,CheckConstraint,Index
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

class Recipe(Base):
    __tablename__="recipes"
    __table_args__ = (
        CheckConstraint(
            "CHAR_LENGTH(TRIM(title)) > 0",
            name="ck_recipes_title_not_empty",
        ),
        CheckConstraint(
            "CHAR_LENGTH(TRIM(cuisine)) > 0",
            name="ck_recipes_cuisine_not_empty",
        ),
        CheckConstraint(
            "CHAR_LENGTH(TRIM(content)) > 0",
            name="ck_recipes_content_not_empty",
        ),
        CheckConstraint(
            "JSON_TYPE(ingredients) = 'ARRAY'",
            name="ck_recipes_ingredients_array",
        ),
        Index(
            "ix_recipes_created_at_id",
            "created_at",
            "id",
        ),
        {"mysql_engine": "InnoDB"},
    )


    id:Mapped[int]=mapped_column(
        Integer,primary_key=True,autoincrement=True
    )

    title:Mapped[str]=mapped_column(
        String(255),nullable=False
    )
    cuisine:Mapped[str]=mapped_column(
        String(100),nullable=False
    )
    ingredients: Mapped[list[str]] = mapped_column(
        JSON(none_as_null=True),
        nullable=False,
    )
    content:Mapped[str]=mapped_column(
        Text,nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=text("(UTC_TIMESTAMP())"),
    )

    def __repr__(self) -> str:
        return f"Recipe(id={self.id}, title={self.title!r})"
        