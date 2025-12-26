from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api import deps
from app.core import security
from app.core.config import settings
from app.core.database import get_sync_db_session
from app.models.user import User
from app.schemas import token, user
from app.schemas.pydantic import ApiResponse

auth_router = APIRouter()


@auth_router.post("/login", response_model=ApiResponse[token.Token])
def login_access_token(
    db: Session = Depends(get_sync_db_session), form_data: OAuth2PasswordRequestForm = Depends()
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    user_obj = db.query(User).filter(User.email == form_data.username).first()
    if not user_obj or not security.verify_password(form_data.password, user_obj.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        data={"sub": user_obj.email}, expires_delta=access_token_expires
    )
    
    token_data = token.Token(
        access_token=access_token,
        token_type="bearer"
    )
    
    return ApiResponse.success(
        data=token_data,
        total=1
    )


@auth_router.post("/register", response_model=ApiResponse[user.User])
def register_user(
    *,
    db: Session = Depends(get_sync_db_session),
    user_in: user.UserCreate,
) -> Any:
    """
    Create new user.
    """
    existing_user = db.query(User).filter(User.email == user_in.email, User.is_deleted == 0).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system.",
        )
    new_user = User(
        email=user_in.email,
        first_name=user_in.firstName,
        last_name=user_in.lastName,
        hashed_password=security.get_password_hash(user_in.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    dataResponse = user.User(
        id=new_user.id,
        email=new_user.email,
        firstName=new_user.first_name,
        lastName=new_user.last_name,
        isDeleted=new_user.is_deleted,
    )

    return ApiResponse.success_with_message(
        message="User registered successfully",
        data=dataResponse,
    )


@auth_router.get("/me", response_model=ApiResponse[user.User])
def read_users_me(
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Get current user.
    """
    return ApiResponse.success(
        data=current_user,
        total=1
    )

