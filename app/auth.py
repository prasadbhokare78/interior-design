from datetime import timedelta, datetime
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, logger
from pydantic import BaseModel
from sqlalchemy.orm import Session
from starlette import status
from app.database import get_db
from app.config import Configuration
from app.models.user_auth import UserAuth
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt, JWTError
from app.models.user_auth import (
    UserAuthCreateResponseSchema, 
    UserAuthCreateSchema,
    UserAuthLoginResponseSchema,
    UserAuthLoginSchema,
    CreateUserRequest,
    Token
)

router = APIRouter(
    prefix='/auth',
    tags=['auth']
)

SECRET_KEY = Configuration.SECRET_KEY
ALGORITHM = Configuration.ALGORITHM

bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
oauth2_bearer = OAuth2PasswordBearer(tokenUrl='auth/token')

db_dependency = Annotated[Session, Depends(get_db)]

async def auth_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get('sub')
        user_id: str = payload.get('id')
        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                                detail='Could not validate user.')
        return {
            'username': username,
            'id': user_id
        }
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail='Could not validate user.')


def authenticate_user(username: str, password: str, db: Session = Depends(get_db)):
    user = db.query(UserAuth).filter(UserAuth.username == username).first()

    if not user:
        return False
    if not bcrypt_context.verify(password, user.password_hash):  # Fixed attribute access
        return False
    return user


def create_access_token(username: str, user_id: int, expires_delta: timedelta):
    encode = {
        'sub': username, 'id': user_id
    }
    expires = datetime.utcnow() + expires_delta
    encode.update({'exp': expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)


class UserAuthRoutes:

    router = APIRouter()

    @staticmethod
    @router.post('/', response_model=UserAuthCreateResponseSchema)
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
                username=new_user.username,
                email=new_user.email,
                created_at=new_user.created_at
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
            user = db.query(UserAuth).filter(UserAuth.email == request.email).first()
            if not user or not UserAuth.verify_password(request.password, user.password_hash):
                raise HTTPException(status_code=401, detail="Invalid Credentials")

            return {
                "username": user.username,
                "email": user.email,
                "created_at": user.created_at
            }
        except Exception as e:
            logger.error(f"Error during login: {e}")
            raise HTTPException(
                status_code=500,
                detail="Something went wrong, please try later"
            )
        
        
    @router.post('/token', response_model=Token)
    async def login_for_access_token(
        form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
        db: Session = Depends(get_db)): 
        
        user = authenticate_user(form_data.username, form_data.password, db)

        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Could not validate user.')
        
        token = create_access_token(user.username, user.id, timedelta(minutes=30))

        return {
            'access_token': token,
            'token_type': 'bearer'
        }