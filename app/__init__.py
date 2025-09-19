from fastapi import FastAPI, Request, status, Depends, HTTPException
from app.database import Database, get_db
import logging
from app.routes import generate_design_routes, user_auth_routes
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.global_constants import GlobalConstants
from app.config import Configuration
from sqlalchemy.orm import Session
from app.models.user_auth import UserAuth


def authenticate_user(email: str, password: str, db: Session = Depends(get_db)):
    """Authenticate user before accessing the generate-design endpoint."""
    user = db.query(UserAuth).filter(UserAuth.email == email).first()
    if not user or not UserAuth.verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return user


def create_app():
    app = FastAPI(title="FastAPI Application", version="1.0.0")

    # Create database tables
    Database.Base.metadata.create_all(bind=Database.engine)

    app.include_router(user_auth_routes.UserAuthRoutes.router, tags=["User Authentication"])
    app.include_router(
        generate_design_routes.GenerateDesignRoutes.router,
        tags=['Generate Design']
    )

    return app
