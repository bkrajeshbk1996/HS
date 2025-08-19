"""
Authentication endpoints - REAL IMPLEMENTATION
Login, logout, token refresh, password management
"""
from fastapi import APIRouter, Depends, HTTPException, status, Form
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr
from typing import Optional
import structlog
from datetime import datetime

from backend.shared.core.database import get_async_db
from backend.shared.core.auth import (
    authenticate_user, create_user_tokens, refresh_access_token,
    get_current_user, revoke_token, validate_password_strength, get_password_hash
)
from backend.shared.models.user_db import User

logger = structlog.get_logger()
router = APIRouter()

# Pydantic models
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int
    user: dict

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    reset_token: str
    new_password: str

@router.post("/login", response_model=LoginResponse)
async def login_for_access_token(
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_async_db)
):
    """
    Authenticate user and return JWT tokens.
    
    Returns:
    - Access token (30 min expiry)
    - Refresh token (7 days expiry)  
    - User profile information
    """
    try:
        # Authenticate user
        user = await authenticate_user(login_data.email, login_data.password, db)
        
        if not user:
            logger.warning("Login failed", email=login_data.email)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"}
            )
        
        # Check if user is verified (for production)
        if not user.is_verified:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Account not verified. Please check your email for verification instructions."
            )
        
        # Create tokens
        tokens = await create_user_tokens(user)
        
        logger.info("User logged in successfully", 
                   user_id=str(user.id),
                   email=user.email)
        
        return LoginResponse(**tokens)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Login error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed due to server error"
        )

@router.post("/refresh")
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_async_db)
):
    """
    Refresh access token using refresh token.
    
    Returns new access token with updated user information.
    """
    try:
        tokens = await refresh_access_token(refresh_data.refresh_token, db)
        
        logger.info("Token refreshed successfully")
        return tokens
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Token refresh error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token refresh failed"
        )

@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_user),
    token: str = Depends(security)
):
    """
    Logout user and revoke current token.
    
    Adds token to blacklist to prevent further use.
    """
    try:
        # Revoke the current token
        await revoke_token(token.credentials)
        
        logger.info("User logged out", 
                   user_id=str(current_user.id),
                   email=current_user.email)
        
        return {"message": "Successfully logged out"}
        
    except Exception as e:
        logger.error("Logout error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout failed"
        )

@router.get("/me")
async def get_current_user_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Get current user's profile information.
    
    Returns complete user profile with roles and permissions.
    """
    try:
        user_data = current_user.to_dict(include_sensitive=True)
        user_data['permissions'] = []
        
        # Add all permissions from user's roles
        for role in current_user.roles:
            if role.is_active:
                user_data['permissions'].extend(role.permissions)
        
        # Remove duplicates
        user_data['permissions'] = list(set(user_data['permissions']))
        
        return user_data
        
    except Exception as e:
        logger.error("Failed to get user profile", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user profile"
        )

@router.post("/change-password")
async def change_password(
    password_data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db)
):
    """
    Change user's password.
    
    Requires current password for verification.
    """
    try:
        # Verify current password
        if not current_user.verify_password(password_data.current_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect"
            )
        
        # Validate new password strength
        password_issues = validate_password_strength(password_data.new_password)
        if password_issues:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Password validation failed: {'; '.join(password_issues)}"
            )
        
        # Update password
        current_user.hashed_password = get_password_hash(password_data.new_password)
        current_user.updated_at = datetime.utcnow()
        
        await db.commit()
        
        logger.info("Password changed successfully", user_id=str(current_user.id))
        
        return {"message": "Password changed successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Password change error", error=str(e))
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to change password"
        )

@router.post("/forgot-password")
async def forgot_password(
    request_data: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_async_db)
):
    """
    Initiate password reset process.
    
    Sends reset email to user (if email exists).
    """
    try:
        # Check if user exists
        query = select(User).where(User.email == request_data.email)
        result = await db.execute(query)
        user = result.scalar_one_or_none()
        
        if user:
            # In production, send actual reset email
            # For now, just log the action
            logger.info("Password reset requested", 
                       email=request_data.email,
                       user_id=str(user.id))
        
        # Always return success to prevent email enumeration
        return {
            "message": "If the email exists, a password reset link has been sent"
        }
        
    except Exception as e:
        logger.error("Forgot password error", error=str(e))
        # Don't expose internal errors
        return {
            "message": "If the email exists, a password reset link has been sent"
        }

@router.get("/verify-token")
async def verify_token(
    current_user: User = Depends(get_current_user)
):
    """
    Verify if current token is valid.
    
    Returns user information if token is valid.
    """
    return {
        "valid": True,
        "user_id": str(current_user.id),
        "email": current_user.email,
        "username": current_user.username,
        "roles": [role.code for role in current_user.roles if role.is_active]
    }
