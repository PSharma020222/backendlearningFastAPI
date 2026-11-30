from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

SQLALCHEMY_DATABASE_URL = 'postgresql://postgres:password123@localhost/FastAPI' #bad practice to put the username password type thing hard code here,

engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

#dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()