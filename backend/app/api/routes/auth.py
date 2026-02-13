"""
CodeQuest AI - Auth Routes
===========================
Authentication and authorization endpoints using MongoDB/Beanie ODM.
"""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core import decode_token, create_token_pair
from app.schemas import (
    UserCreate, UserLogin, UserResponse, AuthResponse, Token,
    TokenRefresh, PasswordChange, APIResponse
)
from app.services import UserService
from app.api.deps import get_current_user
from app.models import User


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user"
)
async def register(
    user_data: UserCreate,
):
    """
    Register a new user account.
    
    - **email**: Valid email address (must be unique)
    - **username**: Unique username (3-50 characters, alphanumeric + underscore)
    - **password**: Strong password (min 8 chars, uppercase, lowercase, digit)
    - **confirm_password**: Must match password
    """
    user_service = UserService()
    
    try:
        user = await user_service.create_user(user_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    # Generate tokens
    tokens = create_token_pair(str(user.id), {"role": user.role.value})
    
    return AuthResponse(
        user=UserResponse.model_validate(user),
        tokens=Token(
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
            expires_in=tokens.expires_in,
        )
    )


@router.post(
    "/login",
    response_model=AuthResponse,
    summary="Login with email and password"
)
async def login(
    credentials: UserLogin,
):
    """
    Authenticate user and receive access tokens.
    
    - **email**: Registered email address
    - **password**: Account password
    """
    user_service = UserService()
    
    auth_response = await user_service.login(
        credentials.email,
        credentials.password
    )
    
    if not auth_response:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return auth_response


@router.post(
    "/refresh",
    response_model=Token,
    summary="Refresh access token"
)
async def refresh_token(
    token_data: TokenRefresh,
):
    """
    Get a new access token using a refresh token.
    
    - **refresh_token**: Valid refresh token
    """
    # Decode refresh token
    payload = decode_token(token_data.refresh_token)
    
    if not payload or payload.type != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify user still exists and is active
    user_service = UserService()
    user = await user_service.get_by_id(payload.sub)
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )
    
    # Generate new tokens
    tokens = create_token_pair(str(user.id), {"role": user.role.value})
    
    return Token(
        access_token=tokens.access_token,
        refresh_token=tokens.refresh_token,
        expires_in=tokens.expires_in,
    )


@router.post(
    "/logout",
    response_model=APIResponse,
    summary="Logout current session"
)
async def logout(
    current_user: User = Depends(get_current_user)
):
    """
    Logout the current user session.
    
    Note: JWT tokens are stateless, so this endpoint is mainly
    for client-side token cleanup and audit logging.
    """
    # In a production system, you might:
    # - Add the token to a blacklist
    # - Log the logout event
    # - Clear server-side session data
    
    return APIResponse(
        success=True,
        message="Successfully logged out"
    )


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user info"
)
async def get_me(
    current_user: User = Depends(get_current_user)
):
    """
    Get the currently authenticated user's information.
    """
    return UserResponse.model_validate(current_user)


@router.post(
    "/change-password",
    response_model=APIResponse,
    summary="Change password"
)
async def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
):
    """
    Change the current user's password.
    
    - **current_password**: Current password for verification
    - **new_password**: New strong password
    - **confirm_password**: Must match new password
    """
    user_service = UserService()
    
    success = await user_service.change_password(
        str(current_user.id),
        password_data.current_password,
        password_data.new_password
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    return APIResponse(
        success=True,
        message="Password changed successfully"
    )


@router.post(
    "/verify-email",
    response_model=APIResponse,
    summary="Verify email address"
)
async def verify_email(
    token: str,
):
    """
    Verify email address using verification token.
    
    - **token**: Email verification token from email link
    """
    # Decode verification token
    payload = decode_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token"
        )
    
    user_service = UserService()
    user = await user_service.get_by_id(payload.sub)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.is_verified = True
    await user.save()
    
    return APIResponse(
        success=True,
        message="Email verified successfully"
    )
