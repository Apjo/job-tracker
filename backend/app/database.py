from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

SQLALCHEMY_DATABASE_URL = "sqlite:///./db.sqlite3"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def ensure_archived_column():
    """Add the archived column to databases created before archive support."""
    with engine.begin() as connection:
        table_names = {
            row[0]
            for row in connection.exec_driver_sql("PRAGMA table_info(applications)")
        }
        if table_names:
            columns = {
                row[1]
                for row in connection.exec_driver_sql("PRAGMA table_info(applications)")
            }
            if "archived" not in columns:
                connection.exec_driver_sql(
                    "ALTER TABLE applications "
                    "ADD COLUMN archived BOOLEAN NOT NULL DEFAULT 0"
                )


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
