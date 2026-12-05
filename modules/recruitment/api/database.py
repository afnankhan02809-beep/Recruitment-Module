from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from modules.recruitment.api.models import Base

DATABASE_URL = "sqlite:///./recruitment.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
    print("All recruitment tables created successfully!")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
