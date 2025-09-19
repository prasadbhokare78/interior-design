from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user_auth import (
    UserAuthCreateSchema,
    UserAuthCreateResponseSchema,
    UserAuthLoginSchema,
    UserAuthLoginResponseSchema
)
from app.models.user_auth import UserAuth
from app.global_constants import GlobalConstants
from fastapi import APIRouter, Depends, status, Query, HTTPException, Request
from fastapi.responses import JSONResponse
from datetime import datetime
from typing import Optional
import logging
from jose import jwt
from app.config import Configuration

# Configure logging
logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)


class UserAuthRoutes:

    router = APIRouter()

    @staticmethod
    @router.post('/register', response_model=UserAuthCreateResponseSchema)
    def create_user_account(request: UserAuthCreateSchema, db: Session = Depends(get_db)):
        """Create a new user account."""
        try:
            # Check if the username already exists
            existing_user = db.query(UserAuth).filter(UserAuth.username == request.username).first()
            if existing_user:
                return {
                    "message": "Username already exists. Please choose a different username.",
                    "username": existing_user.username,
                    "email": existing_user.email,
                    "created_at": existing_user.created_at
                }

            hash_pass = UserAuth.hash_password(request.password)
            new_user = UserAuth(
                username=request.username,
                email=request.email,
                password_hash=hash_pass
            )
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            
            # Return a response matching UserAuthCreateResponseSchema
            return UserAuthCreateResponseSchema(
                id=new_user.id,
                username=new_user.username,
                email=new_user.email,
                created_at=new_user.created_at,
                status=200
            )

        except Exception as e:
            logger.error(f"Error creating user account: {e}")
            raise HTTPException(
                status_code=500,
                detail="Error creating user account"
            )

    @staticmethod
    @router.post('/login', response_model=UserAuthLoginResponseSchema)
    def login_user(request: UserAuthLoginSchema, db: Session = Depends(get_db)):
        """Authenticate user and generate a token."""
        try:
            # print(request.email, request.password)
            user = db.query(UserAuth).filter(UserAuth.email == request.email).first()
            if not user or not UserAuth.verify_password(request.password, user.password_hash):
                raise HTTPException(status_code=401, detail="Invalid Credentials")

            return {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "created_at": user.created_at,
                "status_code": 200
            }
        except Exception as e:
            logger.error(f"Error during login: {e}")
            raise HTTPException(
                status_code=500,
                detail="Something went wrong, please try later"
            )
        
    