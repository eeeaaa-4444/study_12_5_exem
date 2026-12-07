from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

mysql_url = "mysql+pymysql://root:123456@localhost:3306/llm_phone?charset=utf8mb4"

engine = create_engine(
    mysql_url,
    pool_pre_ping=True,
    pool_recycle=4000
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()