from sqlalchemy import create_engine, exc
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import Configuration
from app.models import *
import logging


class Database:
    # Class-level attribute
    Base = declarative_base()

    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    # Database configuration
    DATABASE_URL = Configuration.SQLALCHEMY_DATABASE_URI
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL is not set in the environment variables.")
    engine = create_engine(DATABASE_URL)

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()

    # Create all tables (with error handling)
    try:
        Base.metadata.create_all(bind=engine)
        # logger.info("Database tables created successfully.")
    except exc.SQLAlchemyError as e:
        logger.error(f"Failed to create database tables: {e}")


# Dependency to get the database session
def get_db():
    db = Database.SessionLocal()
    try:
        yield db
    except exc.SQLAlchemyError as e:
        Database.logger.error(f"Database error occurred: {e}")
        db.rollback()  # Rollback in case of error
        raise  # Re-raise the exception for further handling
    finally:
        db.close()
