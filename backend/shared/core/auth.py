"""
Shared authentication and authorization utilities
"""
from fastapi import Depends, HTTPException, status, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import structlog
import httpx
from functools import wraps

from .config import settings
from ..models.user import User, TokenData

logger = structlog.get_logger()

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Security scheme
security = HTTPBearer()

class AuthenticationError(Exception):
    """Authentication related errors"""
    pass

class AuthorizationError(Exception):
    """Authorization related errors"""
    pass

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Generate password hash"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict) -> str:
    """Create JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

async def verify_token(token: str) -> TokenData:
    """Verify and decode JWT token"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise AuthenticationError("Invalid token")
        token_data = TokenData(user_id=user_id)
        return token_data
    except JWTError:
        raise AuthenticationError("Invalid token")

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> User:
    """Get current user from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        token_data = await verify_token(credentials.credentials)
        user = await get_user_by_id(token_data.user_id)
        if user is None:
            raise credentials_exception
        return user
    except AuthenticationError:
        raise credentials_exception

async def get_user_by_id(user_id: str) -> Optional[User]:
    """Get user by ID from database or cache"""
    # Implementation would query database
    # This is a placeholder
    return User(
        id=user_id,
        username="testuser",
        email="test@example.com",
        full_name="Test User",
        is_active=True,
        roles=["user"],
        permissions=["read"]
    )

async def verify_keycloak_token(token: str) -> Dict[str, Any]:
    """Verify token with Keycloak"""
    try:
        # Get Keycloak public key and verify token
        async with httpx.AsyncClient() as client:
            # Get realm info
            realm_url = f"{settings.KEYCLOAK_URL}/realms/{settings.KEYCLOAK_REALM}"
            response = await client.get(realm_url)
            response.raise_for_status()
            
            # Verify token (simplified - in production use proper JWT verification)
            userinfo_url = f"{realm_url}/protocol/openid-connect/userinfo"
            headers = {"Authorization": f"Bearer {token}"}
            user_response = await client.get(userinfo_url, headers=headers)
            user_response.raise_for_status()
            
            return user_response.json()
    except Exception as e:
        logger.error("Keycloak token verification failed", error=str(e))
        raise AuthenticationError("Token verification failed")

def require_permissions(required_permissions: List[str]):
    """Decorator to require specific permissions"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get current user from function dependencies
            current_user = None
            for arg in args:
                if isinstance(arg, User):
                    current_user = arg
                    break
            
            if not current_user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            
            # Check permissions
            user_permissions = set(current_user.permissions or [])
            required_perms = set(required_permissions)
            
            if not required_perms.issubset(user_permissions):
                missing_perms = required_perms - user_permissions
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Missing permissions: {', '.join(missing_perms)}"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def require_roles(required_roles: List[str]):
    """Decorator to require specific roles"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get current user from function dependencies
            current_user = None
            for arg in args:
                if isinstance(arg, User):
                    current_user = arg
                    break
            
            if not current_user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            
            # Check roles
            user_roles = set(current_user.roles or [])
            required_role_set = set(required_roles)
            
            if not required_role_set.intersection(user_roles):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Required roles: {', '.join(required_roles)}"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator

class PermissionChecker:
    """Permission checker class for dependency injection"""
    
    def __init__(self, required_permissions: List[str]):
        self.required_permissions = required_permissions
    
    def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        user_permissions = set(current_user.permissions or [])
        required_perms = set(self.required_permissions)
        
        if not required_perms.issubset(user_permissions):
            missing_perms = required_perms - user_permissions
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing permissions: {', '.join(missing_perms)}"
            )
        
        return current_user

class RoleChecker:
    """Role checker class for dependency injection"""
    
    def __init__(self, required_roles: List[str]):
        self.required_roles = required_roles
    
    def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        user_roles = set(current_user.roles or [])
        required_role_set = set(self.required_roles)
        
        if not required_role_set.intersection(user_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required roles: {', '.join(self.required_roles)}"
            )
        
        return current_user

# Common permission checkers for dependency injection
require_admin = PermissionChecker(["admin:read", "admin:write"])
require_hr_manager = RoleChecker(["hr_manager", "admin"])
require_hiring_manager = RoleChecker(["hiring_manager", "hr_manager", "admin"])
require_workforce_manager = RoleChecker(["workforce_manager", "hr_manager", "admin"])

# Utility functions
async def get_user_permissions(user_id: str) -> List[str]:
    """Get effective permissions for a user"""
    # Implementation would query database for user roles and permissions
    return []

async def check_user_permission(user_id: str, permission: str) -> bool:
    """Check if user has specific permission"""
    user_permissions = await get_user_permissions(user_id)
    return permission in user_permissions

async def audit_log_action(user_id: str, action: str, resource: str, details: Dict[str, Any] = None):
    """Log user action for audit trail"""
    log_entry = {
        "user_id": user_id,
        "action": action,
        "resource": resource,
        "details": details,
        "timestamp": datetime.utcnow().isoformat(),
        "ip_address": None,  # Would be extracted from request
        "user_agent": None   # Would be extracted from request
    }
    
    # Implementation would save to audit log database
    logger.info("User action audited", **log_entry)
