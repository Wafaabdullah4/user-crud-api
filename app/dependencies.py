from fastapi import Header, HTTPException, status, Depends
from sqlmodel import Session, select
from app.models import UserAuth, UserRole, User
from app.database import get_session

# Hapus users_db = {} karena sekarang pakai database

def get_current_user(
    x_user_id: int = Header(..., description="User ID"),
    x_username: str = Header(..., description="Username"), 
    x_user_role: str = Header(..., description="User Role"),
    session: Session = Depends(get_session)
) -> UserAuth:
    """
    Dependency untuk mendapatkan user yang sedang login dari headers
    """
    # Validasi role
    try:
        role = UserRole(x_user_role)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid role"
        )
    
    # Check if user exists in database
    user = session.get(User, x_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if user.username != x_username or user.role != role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user credentials"
        )
    
    return UserAuth(
        user_id=x_user_id,
        username=x_username,
        role=role
    )

def require_admin(current_user: UserAuth = Depends(get_current_user)):
    """
    Dependency untuk memastikan user adalah admin
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user