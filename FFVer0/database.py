from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Database URL - can be overridden by environment variable
# DATABASE_URL = "postgresql://postgres:YOUR_PASSWORD_HERE@localhost:5432/tech_pipeline_db"
# We use %40 instead of @ because @ is a special separator character
DATABASE_URL = "postgresql+pg8000://postgres:Ashfin20055%40@127.0.0.1:5432/tech_pipeline_db"

# Create SQLAlchemy engine
engine = create_engine(DATABASE_URL)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class for models
Base = declarative_base()


# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
