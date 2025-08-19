from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..crud import reminder as crud_reminder
from ..schemas.reminder import ReminderCreate, ReminderUpdate, ReminderResponse
from ..models.user import User
from ..models.reminder import ReminderStatus
from .deps import get_current_active_user

router = APIRouter()


@router.get("/", response_model=List[ReminderResponse])
def read_reminders(
    skip: int = 0,
    limit: int = 100,
    status: Optional[ReminderStatus] = Query(None, description="Filter by reminder status"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Retrieve reminders"""
    if status:
        reminders = crud_reminder.get_reminders_by_status(
            db, owner_id=current_user.id, status=status, skip=skip, limit=limit
        )
    else:
        reminders = crud_reminder.get_reminders(
            db, owner_id=current_user.id, skip=skip, limit=limit
        )
    
    # Add customer and user names to response
    response_reminders = []
    for reminder in reminders:
        reminder_dict = reminder.__dict__.copy()
        reminder_dict['customer_name'] = reminder.customer.name if reminder.customer else None
        reminder_dict['created_by_name'] = reminder.created_by_user.full_name if reminder.created_by_user else None
        response_reminders.append(ReminderResponse(**reminder_dict))
    
    return response_reminders


@router.post("/", response_model=ReminderResponse)
def create_reminder(
    reminder: ReminderCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Create new reminder"""
    db_reminder = crud_reminder.create_reminder(
        db=db, reminder=reminder, created_by=current_user.id, owner_id=current_user.id
    )
    if not db_reminder:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Add customer and user names to response
    reminder_dict = db_reminder.__dict__.copy()
    reminder_dict['customer_name'] = db_reminder.customer.name if db_reminder.customer else None
    reminder_dict['created_by_name'] = current_user.full_name
    
    return ReminderResponse(**reminder_dict)


@router.get("/customer/{customer_id}", response_model=List[ReminderResponse])
def read_customer_reminders(
    customer_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get reminders for a specific customer"""
    reminders = crud_reminder.get_customer_reminders(
        db, customer_id=customer_id, owner_id=current_user.id, skip=skip, limit=limit
    )
    
    # Add customer and user names to response
    response_reminders = []
    for reminder in reminders:
        reminder_dict = reminder.__dict__.copy()
        reminder_dict['customer_name'] = reminder.customer.name if reminder.customer else None
        reminder_dict['created_by_name'] = reminder.created_by_user.full_name if reminder.created_by_user else None
        response_reminders.append(ReminderResponse(**reminder_dict))
    
    return response_reminders


@router.get("/{reminder_id}", response_model=ReminderResponse)
def read_reminder(
    reminder_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get reminder by ID"""
    reminder = crud_reminder.get_reminder(db, reminder_id=reminder_id, owner_id=current_user.id)
    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")
    
    # Add customer and user names to response
    reminder_dict = reminder.__dict__.copy()
    reminder_dict['customer_name'] = reminder.customer.name if reminder.customer else None
    reminder_dict['created_by_name'] = reminder.created_by_user.full_name if reminder.created_by_user else None
    
    return ReminderResponse(**reminder_dict)


@router.put("/{reminder_id}", response_model=ReminderResponse)
def update_reminder(
    reminder_id: int,
    reminder: ReminderUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Update reminder"""
    db_reminder = crud_reminder.update_reminder(
        db, reminder_id=reminder_id, reminder_update=reminder, owner_id=current_user.id
    )
    if not db_reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")
    
    # Add customer and user names to response
    reminder_dict = db_reminder.__dict__.copy()
    reminder_dict['customer_name'] = db_reminder.customer.name if db_reminder.customer else None
    reminder_dict['created_by_name'] = db_reminder.created_by_user.full_name if db_reminder.created_by_user else None
    
    return ReminderResponse(**reminder_dict)


@router.delete("/{reminder_id}")
def delete_reminder(
    reminder_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Delete reminder"""
    success = crud_reminder.delete_reminder(db, reminder_id=reminder_id, owner_id=current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Reminder not found")
    return {"message": "Reminder deleted successfully"}


@router.get("/scheduled/pending", response_model=List[ReminderResponse])
def get_scheduled_reminders(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get reminders that are scheduled to be sent"""
    reminders = crud_reminder.get_scheduled_reminders(db, owner_id=current_user.id)
    
    # Add customer and user names to response
    response_reminders = []
    for reminder in reminders:
        reminder_dict = reminder.__dict__.copy()
        reminder_dict['customer_name'] = reminder.customer.name if reminder.customer else None
        reminder_dict['created_by_name'] = reminder.created_by_user.full_name if reminder.created_by_user else None
        response_reminders.append(ReminderResponse(**reminder_dict))
    
    return response_reminders


@router.post("/{reminder_id}/mark-sent", response_model=ReminderResponse)
def mark_reminder_sent(
    reminder_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Mark reminder as sent (for testing purposes)"""
    # First verify the reminder belongs to the current user
    reminder = crud_reminder.get_reminder(db, reminder_id=reminder_id, owner_id=current_user.id)
    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")
    
    db_reminder = crud_reminder.mark_reminder_as_sent(db, reminder_id=reminder_id)
    if not db_reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")
    
    # Add customer and user names to response
    reminder_dict = db_reminder.__dict__.copy()
    reminder_dict['customer_name'] = db_reminder.customer.name if db_reminder.customer else None
    reminder_dict['created_by_name'] = db_reminder.created_by_user.full_name if db_reminder.created_by_user else None
    
    return ReminderResponse(**reminder_dict)


@router.post("/{reminder_id}/mark-failed", response_model=ReminderResponse)
def mark_reminder_failed(
    reminder_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Mark reminder as failed (for testing purposes)"""
    # First verify the reminder belongs to the current user
    reminder = crud_reminder.get_reminder(db, reminder_id=reminder_id, owner_id=current_user.id)
    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")
    
    db_reminder = crud_reminder.mark_reminder_as_failed(db, reminder_id=reminder_id)
    if not db_reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")
    
    # Add customer and user names to response
    reminder_dict = db_reminder.__dict__.copy()
    reminder_dict['customer_name'] = db_reminder.customer.name if db_reminder.customer else None
    reminder_dict['created_by_name'] = db_reminder.created_by_user.full_name if db_reminder.created_by_user else None
    
    return ReminderResponse(**reminder_dict)

