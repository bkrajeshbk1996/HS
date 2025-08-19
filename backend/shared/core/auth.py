"""
Authentication and Authorization - REAL IMPLEMENTATION
JWT-based authentication with role-based access control
"""
import os
from datetime import datetime, timedelta
from typing import Optional, List
import jwt
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import structlog

from backend.shared.models.user_db import User, Role
from backend.shared.core.database import get_async_db

logger = structlog.get_logger()

# Security configuration
SECRET_KEY = os.getenv("JWT_SECRET", "your-secret-key-change-this-immediately")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Bearer token scheme
security = HTTPBearer()

# Token blacklist (in production, use Redis)
token_blacklist = set()

class AuthenticationError(HTTPException):
    """Custom authentication error"""
    def __init__(self, detail: str = "Authentication failed"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"}
        )

class AuthorizationError(HTTPException):
    """Custom authorization error"""
    def __init__(self, detail: str = "Insufficient permissions"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail
        )

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    })
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict) -> str:
    """Create JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=7)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    })
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def authenticate_user(email: str, password: str, db: AsyncSession) -> Optional[User]:
    """Authenticate user with email and password"""
    try:
        # Get user from database
        query = select(User).where(
            User.email == email,
            User.is_active == True
        )
        result = await db.execute(query)
        user = result.scalar_one_or_none()
        
        if not user:
            logger.warning("Authentication failed - user not found", email=email)
            return None
        
        # Verify password
        if not verify_password(password, user.hashed_password):
            logger.warning("Authentication failed - invalid password", email=email)
            return None
        
        # Update last login
        user.last_login = datetime.utcnow()
        await db.commit()
        
        logger.info("User authenticated successfully", 
                   user_id=str(user.id), 
                   email=email)
        
        return user
        
    except Exception as e:
        logger.error("Authentication error", error=str(e))
        return None

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_async_db)
) -> User:
    """
    Get current authenticated user from JWT token.
    
    Validates token and returns user object with roles and permissions.
    """
    token = credentials.credentials
    
    # Check if token is blacklisted
    if token in token_blacklist:
        raise AuthenticationError("Token has been revoked")
    
    try:
        # Decode JWT token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Validate token type
        if payload.get("type") != "access":
            raise AuthenticationError("Invalid token type")
        
        # Get user ID from token
        user_id: str = payload.get("sub")
        if user_id is None:
            raise AuthenticationError("Invalid token payload")
        
        # Get user from database with roles
        query = select(User).where(
            User.id == user_id,
            User.is_active == True
        ).options(
            # Load roles for permission checking
            selectinload(User.roles)
        )
        
        result = await db.execute(query)
        user = result.scalar_one_or_none()
        
        if user is None:
            raise AuthenticationError("User not found")
        
        if not user.is_active:
            raise AuthenticationError("User account is deactivated")
        
        logger.debug("User authenticated from token", user_id=str(user.id))
        return user
        
    except jwt.ExpiredSignatureError:
        raise AuthenticationError("Token has expired")
    except jwt.JWTError:
        raise AuthenticationError("Invalid token")
    except Exception as e:
        logger.error("Token validation error", error=str(e))
        raise AuthenticationError("Token validation failed")

def require_permissions(required_permissions: List[str]):
    """
    Dependency factory for permission-based access control.
    
    Usage:
    @router.get("/admin-only")
    async def admin_endpoint(user: User = Depends(require_permissions(["admin:read"]))):
        ...
    """
    def permission_checker(current_user: User = Depends(get_current_user)) -> User:
        """Check if user has required permissions"""
        
        # Superuser bypasses all permission checks
        if current_user.is_superuser:
            return current_user
        
        # Check each required permission
        for permission in required_permissions:
            if not current_user.has_permission(permission):
                logger.warning("Permission denied",
                             user_id=str(current_user.id),
                             required_permission=permission,
                             user_permissions=[role.name for role in current_user.roles])
                
                raise AuthorizationError(
                    f"Permission '{permission}' required for this operation"
                )
        
        return current_user
    
    return permission_checker

def require_roles(required_roles: List[str]):
    """
    Dependency factory for role-based access control.
    
    Usage:
    @router.get("/hr-only")
    async def hr_endpoint(user: User = Depends(require_roles(["hr_manager", "recruiter"]))):
        ...
    """
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        """Check if user has any of the required roles"""
        
        # Superuser bypasses role checks
        if current_user.is_superuser:
            return current_user
        
        user_roles = [role.code for role in current_user.roles if role.is_active]
        
        # Check if user has any of the required roles
        if not any(role in user_roles for role in required_roles):
            logger.warning("Role access denied",
                         user_id=str(current_user.id),
                         required_roles=required_roles,
                         user_roles=user_roles)
            
            raise AuthorizationError(
                f"One of these roles required: {', '.join(required_roles)}"
            )
        
        return current_user

    return role_checker

async def revoke_token(token: str) -> bool:
    """Revoke a token (add to blacklist)"""
    try:
        # Decode to validate format
        jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Add to blacklist
        token_blacklist.add(token)
        
        logger.info("Token revoked successfully")
        return True
        
    except jwt.InvalidTokenError:
        return False

async def create_user_tokens(user: User) -> Dict[str, Any]:
    """Create access and refresh tokens for user"""
    
    # Create token payload
    token_data = {
        "sub": str(user.id),
        "email": user.email,
        "username": user.username,
        "roles": [role.code for role in user.roles if role.is_active],
        "is_superuser": user.is_superuser
    }
    
    # Create tokens
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token({"sub": str(user.id)})
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # seconds
        "user": user.to_dict()
    }

async def refresh_access_token(refresh_token: str, db: AsyncSession) -> Dict[str, Any]:
    """Create new access token from refresh token"""
    try:
        # Decode refresh token
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
        
        if payload.get("type") != "refresh":
            raise AuthenticationError("Invalid token type")
        
        user_id = payload.get("sub")
        if not user_id:
            raise AuthenticationError("Invalid token payload")
        
        # Get current user
        query = select(User).where(User.id == user_id, User.is_active == True)
        result = await db.execute(query)
        user = result.scalar_one_or_none()
        
        if not user:
            raise AuthenticationError("User not found")
        
        # Create new access token
        return await create_user_tokens(user)
        
    except jwt.ExpiredSignatureError:
        raise AuthenticationError("Refresh token has expired")
    except jwt.JWTError:
        raise AuthenticationError("Invalid refresh token")

# Password validation
def validate_password_strength(password: str) -> List[str]:
    """Validate password strength and return list of issues"""
    issues = []
    
    if len(password) < 8:
        issues.append("Password must be at least 8 characters long")
    
    if not re.search(r"[A-Z]", password):
        issues.append("Password must contain at least one uppercase letter")
    
    if not re.search(r"[a-z]", password):
        issues.append("Password must contain at least one lowercase letter")
    
    if not re.search(r"\d", password):
        issues.append("Password must contain at least one digit")
    
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        issues.append("Password must contain at least one special character")
    
    return issues

# Permission constants
PERMISSIONS = {
    "candidates": ["create", "read", "update", "delete", "view_sensitive"],
    "demands": ["create", "read", "update", "delete", "approve"],
    "interviews": ["create", "read", "update", "delete", "schedule"],
    "reports": ["read", "export", "create"],
    "users": ["create", "read", "update", "delete", "manage_roles"],
    "admin": ["read", "write", "manage"]
}