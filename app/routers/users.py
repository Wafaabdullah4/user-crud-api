from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime
from typing import List
from sqlmodel import Session, select
from app.models import UserCreate, UserUpdate, UserResponse, UserRole, UserAuth, User
from app.dependencies import get_current_user, require_admin
from app.database import get_session

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, session: Session = Depends(get_session)):
    """
    Create new user - bisa diakses oleh semua orang
    """
    # Check if username already exists
    existing_user = session.exec(select(User).where(User.username == user.username)).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )
    
    # Check if email already exists
    existing_email = session.exec(select(User).where(User.email == user.email)).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists"
        )
    
    # Create new user
    db_user = User(
        username=user.username,
        email=user.email,
        password=user.password,  # Masih plain text, bisa ditambah bcrypt nanti
        role=user.role
    )
    
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    
    return UserResponse.model_validate(db_user)

@router.get("/", response_model=List[UserResponse])
def get_all_users(
    current_user: UserAuth = Depends(require_admin),
    session: Session = Depends(get_session)
):
    """
    Get all users - hanya bisa diakses oleh admin
    """
    users = session.exec(select(User)).all()
    return [UserResponse.model_validate(user) for user in users]

@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    current_user: UserAuth = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get user by ID - admin bisa akses semua, staff hanya bisa akses data sendiri
    """
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Staff hanya bisa melihat data sendiri
    if current_user.role == UserRole.STAFF and current_user.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return UserResponse.model_validate(user)

@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_update: UserUpdate,
    current_user: UserAuth = Depends(require_admin),
    session: Session = Depends(get_session)
):
    """
    Update user - hanya bisa diakses oleh admin
    """
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update fields jika provided
    update_data = user_update.model_dump(exclude_unset=True)
    
    # Check unique constraints
    if "username" in update_data:
        existing_user = session.exec(select(User).where(
            User.username == update_data["username"], 
            User.id != user_id
        )).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already exists"
            )
    
    if "email" in update_data:
        existing_email = session.exec(select(User).where(
            User.email == update_data["email"],
            User.id != user_id
        )).first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )
    
    # Apply updates
    for field, value in update_data.items():
        setattr(user, field, value)
    
    user.updated_at = datetime.now()
    session.add(user)
    session.commit()
    session.refresh(user)
    
    return UserResponse.model_validate(user)

@router.delete("/{user_id}", status_code=status.HTTP_200_OK)
def delete_user(
    user_id: int,
    current_user: UserAuth = Depends(require_admin),
    session: Session = Depends(get_session)
):
    """
    Delete user - hanya bisa diakses oleh admin
    """
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Prevent self-deletion
    if user_id == current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    session.delete(user)
    session.commit()
    return {"message": f"User {user.username} deleted successfully"}