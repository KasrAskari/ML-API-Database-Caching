from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from database_caching.config import DATABASE_URL


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=False)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine)

Base = declarative_base()


def check_database_connection() -> bool:
    """Check whether the database connection is available."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return True

    except Exception:
        return False
    

def create_tables() -> None:
   
    """Create all registered database tables."""
    
    from database_caching import models

    Base.metadata.create_all(bind=engine)
    
    
def get_db():
    """Provide a database session and ensure proper cleanup."""
    db = SessionLocal()

    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()