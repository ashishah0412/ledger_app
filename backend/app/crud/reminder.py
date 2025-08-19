from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, desc, func
from typing import Optional, List
from datetime import datetime, date
from ..models.reminder import Reminder, ReminderStatus
from ..models.customer import Customer
from ..schemas.reminder import ReminderCreate, ReminderUpdate


def get_reminder(db: Session, reminder_id: int, owner_id: int) -> Optional[Reminder]:
    return db.query(Reminder).join(Customer).filter(
        and_(
            Reminder.id == reminder_id,
            Customer.owner_id == owner_id
        )
    ).options(joinedload(Reminder.customer)).first()


def get_reminders(db: Session, owner_id: int, skip: int = 0, limit: int = 100) -> List[Reminder]:
    return db.query(Reminder).join(Customer).filter(
        Customer.owner_id == owner_id
    ).options(joinedload(Reminder.customer)).order_by(desc(Reminder.created_at)).offset(skip).limit(limit).all()


def get_customer_reminders(db: Session, customer_id: int, owner_id: int, skip: int = 0, limit: int = 100) -> List[Reminder]:
    return db.query(Reminder).join(Customer).filter(
        and_(
            Reminder.customer_id == customer_id,
            Customer.owner_id == owner_id
        )
    ).options(joinedload(Reminder.customer)).order_by(desc(Reminder.created_at)).offset(skip).limit(limit).all()


def create_reminder(db: Session, reminder: ReminderCreate, created_by: int, owner_id: int) -> Optional[Reminder]:
    # Verify customer belongs to owner
    customer = db.query(Customer).filter(
        and_(Customer.id == reminder.customer_id, Customer.owner_id == owner_id)
    ).first()
    
    if not customer:
        return None
    
    db_reminder = Reminder(
        **reminder.dict(),
        created_by=created_by
    )
    db.add(db_reminder)
    db.commit()
    db.refresh(db_reminder)
    return db_reminder


def update_reminder(db: Session, reminder_id: int, reminder_update: ReminderUpdate, owner_id: int) -> Optional[Reminder]:
    db_reminder = db.query(Reminder).join(Customer).filter(
        and_(
            Reminder.id == reminder_id,
            Customer.owner_id == owner_id
        )
    ).first()
    
    if not db_reminder:
        return None
    
    update_data = reminder_update.dict(exclude_unset=True)
    
    # Handle status changes
    if 'status' in update_data:
        if update_data['status'] == ReminderStatus.SENT and not db_reminder.sent_date:
            update_data['sent_date'] = datetime.utcnow()
    
    for field, value in update_data.items():
        setattr(db_reminder, field, value)
    
    db.commit()
    db.refresh(db_reminder)
    return db_reminder


def delete_reminder(db: Session, reminder_id: int, owner_id: int) -> bool:
    db_reminder = db.query(Reminder).join(Customer).filter(
        and_(
            Reminder.id == reminder_id,
            Customer.owner_id == owner_id
        )
    ).first()
    
    if db_reminder:
        db.delete(db_reminder)
        db.commit()
        return True
    return False


def get_scheduled_reminders(db: Session, owner_id: int = None) -> List[Reminder]:
    """Get reminders that are scheduled to be sent now or in the past"""
    now = datetime.utcnow()
    query = db.query(Reminder).join(Customer).filter(
        and_(
            Reminder.scheduled_date <= now,
            Reminder.status == ReminderStatus.SCHEDULED
        )
    ).options(joinedload(Reminder.customer))
    
    if owner_id:
        query = query.filter(Customer.owner_id == owner_id)
    
    return query.all()


def mark_reminder_as_sent(db: Session, reminder_id: int) -> Optional[Reminder]:
    """Mark a reminder as sent"""
    db_reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()
    if db_reminder:
        db_reminder.status = ReminderStatus.SENT
        db_reminder.sent_date = datetime.utcnow()
        db.commit()
        db.refresh(db_reminder)
    return db_reminder


def mark_reminder_as_failed(db: Session, reminder_id: int) -> Optional[Reminder]:
    """Mark a reminder as failed"""
    db_reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()
    if db_reminder:
        db_reminder.status = ReminderStatus.FAILED
        db.commit()
        db.refresh(db_reminder)
    return db_reminder


def get_reminders_by_status(db: Session, owner_id: int, status: ReminderStatus, skip: int = 0, limit: int = 100) -> List[Reminder]:
    return db.query(Reminder).join(Customer).filter(
        and_(
            Customer.owner_id == owner_id,
            Reminder.status == status
        )
    ).options(joinedload(Reminder.customer)).order_by(desc(Reminder.created_at)).offset(skip).limit(limit).all()


def create_recurring_reminder(db: Session, reminder_id: int) -> Optional[Reminder]:
    """Create next occurrence of a recurring reminder"""
    original_reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()
    
    if not original_reminder or not original_reminder.is_recurring:
        return None
    
    from datetime import timedelta
    next_date = original_reminder.scheduled_date + timedelta(days=original_reminder.recurring_interval_days)
    
    new_reminder = Reminder(
        customer_id=original_reminder.customer_id,
        reminder_type=original_reminder.reminder_type,
        message=original_reminder.message,
        scheduled_date=next_date,
        is_recurring=True,
        recurring_interval_days=original_reminder.recurring_interval_days,
        created_by=original_reminder.created_by
    )
    
    db.add(new_reminder)
    db.commit()
    db.refresh(new_reminder)
    return new_reminder

