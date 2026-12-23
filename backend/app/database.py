import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy.engine import URL
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,DeclarativeBase,Session
from collections.abc import Generator

BASE_DIR=Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

required_variables = {
    "DB_HOST": DB_HOST,
    "DB_PORT": DB_PORT,
    "DB_USER": DB_USER,
    "DB_PASSWORD": DB_PASSWORD,
    "DB_NAME": DB_NAME,
}

missing_variables=[
    name for name,value in required_variables.items()
    if not name
]

if missing_variables:
    raise RuntimeError(f"Missing database configuration: {', '.join(missing_variables)}")
try:
    DB_PORT=int(DB_PORT)
except ValueError:
    raise RuntimeError("DB_PORT must be a valid integer.") from None
if not 1 <= DB_PORT <= 65535:
    raise RuntimeError("DB_PORT must be between 1 and 65535.")

DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
    query={"charset": "utf8mb4"},
)    

engine=create_engine(
    DATABASE_URL,
    pool_size=5,
    max_overflow=10,
    pool_timeout=30,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False,
)

sessionLocal=sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,)

class Base(DeclarativeBase):
    pass

def get_db() -> Generator[Session, None, None]:
    db = sessionLocal()

    try:
        yield db
    finally:
        db.close()
           