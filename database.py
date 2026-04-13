from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Credenciales basadas en tu docker-compose.yml
SQLALCHEMY_DATABASE_URL = "postgresql://admin:admin123@localhost:5432/agent_bd"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()