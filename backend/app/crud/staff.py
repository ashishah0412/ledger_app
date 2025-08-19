from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_
from typing import Optional, List
from ..models.user import User, UserRole
from ..models.staff import StaffPermission
from ..schemas.staff import StaffInvite, StaffPermissionUpdate
from ..core.security import get_password_hash
import secrets
import string


def get_staff_permission(db: Session, staff_user_id: int, owner_id: int) -> Optional[StaffPermission]:
    return db.query(StaffPermission).filter(
        and_(
            StaffPermission.staff_user_id == staff_user_id,
            StaffPermission.owner_id == owner_id
        )
    ).first()


def get_staff_members(db: Session, owner_id: int) -> List[dict]:
    """Get all staff members for an owner"""
    staff_permissions = db.query(StaffPermission).filter(
        StaffPermission.owner_id == owner_id
    ).options(joinedload(StaffPermission.staff_user)).all()
    
    staff_members = []
    for permission in staff_permissions:
        staff_members.append({
            "user_id": permission.staff_user.id,
            "email": permission.staff_user.email,
            "full_name": permission.staff_user.full_name,
            "is_active": permission.staff_user.is_active,
            "permissions": permission
        })
    
    return staff_members


def invite_staff_member(db: Session, staff_invite: StaffInvite, owner_id: int) -> Optional[dict]:
    """Invite a new staff member"""
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == staff_invite.email).first()
    
    if existing_user:
        # Check if already a staff member for this owner
        existing_permission = get_staff_permission(db, existing_user.id, owner_id)
        if existing_permission:
            return None  # Already a staff member
        
        # Add permissions for existing user
        staff_permission = StaffPermission(
            staff_user_id=existing_user.id,
            owner_id=owner_id,
            can_manage_customers=staff_invite.can_manage_customers,
            can_manage_ledgers=staff_invite.can_manage_ledgers,
            can_manage_payments=staff_invite.can_manage_payments,
            can_view_analytics=staff_invite.can_view_analytics,
            can_send_reminders=staff_invite.can_send_reminders,
            can_export_data=staff_invite.can_export_data
        )
        db.add(staff_permission)
        db.commit()
        db.refresh(staff_permission)
        
        return {
            "user_id": existing_user.id,
            "email": existing_user.email,
            "full_name": existing_user.full_name,
            "is_active": existing_user.is_active,
            "permissions": staff_permission
        }
    
    # Create new user with temporary password
    temp_password = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(12))
    
    new_user = User(
        email=staff_invite.email,
        hashed_password=get_password_hash(temp_password),
        full_name=staff_invite.full_name,
        role=UserRole.STAFF,
        is_verified=False
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create permissions
    staff_permission = StaffPermission(
        staff_user_id=new_user.id,
        owner_id=owner_id,
        can_manage_customers=staff_invite.can_manage_customers,
        can_manage_ledgers=staff_invite.can_manage_ledgers,
        can_manage_payments=staff_invite.can_manage_payments,
        can_view_analytics=staff_invite.can_view_analytics,
        can_send_reminders=staff_invite.can_send_reminders,
        can_export_data=staff_invite.can_export_data
    )
    db.add(staff_permission)
    db.commit()
    db.refresh(staff_permission)
    
    return {
        "user_id": new_user.id,
        "email": new_user.email,
        "full_name": new_user.full_name,
        "is_active": new_user.is_active,
        "permissions": staff_permission,
        "temp_password": temp_password  # Only returned for new users
    }


def update_staff_permissions(db: Session, staff_user_id: int, permission_update: StaffPermissionUpdate, owner_id: int) -> Optional[StaffPermission]:
    """Update staff member permissions"""
    staff_permission = get_staff_permission(db, staff_user_id, owner_id)
    
    if not staff_permission:
        return None
    
    update_data = permission_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(staff_permission, field, value)
    
    db.commit()
    db.refresh(staff_permission)
    return staff_permission


def revoke_staff_access(db: Session, staff_user_id: int, owner_id: int) -> bool:
    """Revoke staff member access"""
    staff_permission = get_staff_permission(db, staff_user_id, owner_id)
    
    if staff_permission:
        db.delete(staff_permission)
        db.commit()
        return True
    return False


def check_staff_permission(db: Session, staff_user_id: int, owner_id: int, permission_name: str) -> bool:
    """Check if staff member has specific permission"""
    staff_permission = get_staff_permission(db, staff_user_id, owner_id)
    
    if not staff_permission:
        return False
    
    return getattr(staff_permission, permission_name, False)


def get_owners_for_staff(db: Session, staff_user_id: int) -> List[User]:
    """Get all owners that a staff member works for"""
    permissions = db.query(StaffPermission).filter(
        StaffPermission.staff_user_id == staff_user_id
    ).options(joinedload(StaffPermission.owner)).all()
    
    return [permission.owner for permission in permissions]

