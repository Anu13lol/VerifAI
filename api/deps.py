import sys
from pathlib import Path
from typing import Generator

sys.path.insert(0, str(Path(__file__).parent.parent / "python"))

from database import SessionLocal

def get_db() -> Generator:
    """
    A FastAPI dependency to yield a database session per request.
    The try/finally block guarantees the connection is returned to the pool 
    even if the endpoint throws a hard exception.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()