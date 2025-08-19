from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..crud import staff as crud_staff
from ..schemas.staff import StaffInvite, StaffPermissionUpdate, StaffMemberResponse, StaffPermissionResponse
from ..models.user import User
from .deps import get_current_owner

router = APIRouter()


@router.get("/", response_model=List[StaffMemberResponse])
def read_staff_members(
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
) -> Any:
    """Get all staff members for the current owner"""
    staff_members = crud_staff.get_staff_members(db, owner_id=current_user.id)
    return [StaffMemberResponse(**member) for member in staff_members]


@router.post("/invite", response_model=StaffMemberResponse)
def invite_staff_member(
    staff_invite: StaffInvite,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
) -> Any:
    """Invite a new staff member"""
    result = crud_staff.invite_staff_member(db, staff_invite=staff_invite, owner_id=current_user.id)
    
    if not result:
        raise HTTPException(
            status_code=400,
            detail="User is already a staff member for this business"
        )
    
    # If this was a new user, we should send them an email with their temporary password
    # For now, we'll just return the result
    if 'temp_password' in result:
        # In a real application, you would send an email here
        # and not return the password in the response
        pass
    
    return StaffMemberResponse(**result)


@router.get("/{staff_user_id}/permissions", response_model=StaffPermissionResponse)
def get_staff_permissions(
    staff_user_id: int,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
) -> Any:
    """Get permissions for a specific staff member"""
    permissions = crud_staff.get_staff_permission(db, staff_user_id=staff_user_id, owner_id=current_user.id)
    if not permissions:
        raise HTTPException(status_code=404, detail="Staff member not found")
    
    return permissions


@router.put("/{staff_user_id}/permissions", response_model=StaffPermissionResponse)
def update_staff_permissions(
    staff_user_id: int,
    permission_update: StaffPermissionUpdate,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
) -> Any:
    """Update permissions for a staff member"""
    permissions = crud_staff.update_staff_permissions(
        db, staff_user_id=staff_user_id, permission_update=permission_update, owner_id=current_user.id
    )
    
    if not permissions:
        raise HTTPException(status_code=404, detail="Staff member not found")
    
    return permissions


@router.delete("/{staff_user_id}")
def revoke_staff_access(
    staff_user_id: int,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
) -> Any:
    """Revoke staff member access"""
    success = crud_staff.revoke_staff_access(db, staff_user_id=staff_user_id, owner_id=current_user.id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Staff member not found")
    
    return {"message": "Staff access revoked successfully"}


@router.get("/{staff_user_id}/check-permission/{permission_name}")
def check_staff_permission(
    staff_user_id: int,
    permission_name: str,
    current_user: User = Depends(get_current_owner),
    db: Session = Depends(get_db)
) -> Any:
    """Check if staff member has a specific permission"""
    valid_permissions = [
        "can_manage_customers",
        "can_manage_ledgers", 
        "can_manage_payments",
        "can_view_analytics",
        "can_send_reminders",
        "can_export_data"
    ]
    
    if permission_name not in valid_permissions:
        raise HTTPException(status_code=400, detail="Invalid permission name")
    
    has_permission = crud_staff.check_staff_permission(
        db, staff_user_id=staff_user_id, owner_id=current_user.id, permission_name=permission_name
    )
    
    return {"has_permission": has_permission}

