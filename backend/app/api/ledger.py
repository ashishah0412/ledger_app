from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, File, UploadFile
from sqlalchemy.orm import Session
import os
import uuid
from pathlib import Path

from ..db.database import get_db
from ..crud import ledger as crud_ledger
from ..schemas.ledger import LedgerEntryCreate, LedgerEntryUpdate, LedgerEntryResponse
from ..models.user import User
from ..models.ledger import TransactionType
from .deps import get_current_active_user

router = APIRouter()

# Create uploads directory if it doesn't exist
UPLOAD_DIR = Path("uploads/receipts")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/", response_model=List[LedgerEntryResponse])
def read_ledger_entries(
    skip: int = 0,
    limit: int = 100,
    transaction_type: Optional[TransactionType] = Query(None, description="Filter by transaction type"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Retrieve ledger entries"""
    if transaction_type:
        entries = crud_ledger.get_ledger_entries_by_type(
            db, owner_id=current_user.id, transaction_type=transaction_type, skip=skip, limit=limit
        )
    else:
        entries = crud_ledger.get_ledger_entries(
            db, owner_id=current_user.id, skip=skip, limit=limit
        )
    
    # Add customer and user names to response
    response_entries = []
    for entry in entries:
        entry_dict = entry.__dict__.copy()
        entry_dict['customer_name'] = entry.customer.name if entry.customer else None
        entry_dict['created_by_name'] = entry.created_by_user.full_name if entry.created_by_user else None
        response_entries.append(LedgerEntryResponse(**entry_dict))
    
    return response_entries


@router.post("/", response_model=LedgerEntryResponse)
def create_ledger_entry(
    entry: LedgerEntryCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Create new ledger entry"""
    try:
        db_entry = crud_ledger.create_ledger_entry(
            db=db, entry=entry, created_by=current_user.id, owner_id=current_user.id
        )
        if not db_entry:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        # Add customer and user names to response
        entry_dict = db_entry.__dict__.copy()
        entry_dict['customer_name'] = db_entry.customer.name if db_entry.customer else None
        entry_dict['created_by_name'] = current_user.full_name
        
        return LedgerEntryResponse(**entry_dict)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/customer/{customer_id}", response_model=List[LedgerEntryResponse])
def read_customer_ledger_entries(
    customer_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get ledger entries for a specific customer"""
    entries = crud_ledger.get_customer_ledger_entries(
        db, customer_id=customer_id, owner_id=current_user.id, skip=skip, limit=limit
    )
    
    # Add customer and user names to response
    response_entries = []
    for entry in entries:
        entry_dict = entry.__dict__.copy()
        entry_dict['customer_name'] = entry.customer.name if entry.customer else None
        entry_dict['created_by_name'] = entry.created_by_user.full_name if entry.created_by_user else None
        response_entries.append(LedgerEntryResponse(**entry_dict))
    
    return response_entries


@router.get("/{entry_id}", response_model=LedgerEntryResponse)
def read_ledger_entry(
    entry_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get ledger entry by ID"""
    entry = crud_ledger.get_ledger_entry(db, entry_id=entry_id, owner_id=current_user.id)
    if not entry:
        raise HTTPException(status_code=404, detail="Ledger entry not found")
    
    # Add customer and user names to response
    entry_dict = entry.__dict__.copy()
    entry_dict['customer_name'] = entry.customer.name if entry.customer else None
    entry_dict['created_by_name'] = entry.created_by_user.full_name if entry.created_by_user else None
    
    return LedgerEntryResponse(**entry_dict)


@router.put("/{entry_id}", response_model=LedgerEntryResponse)
def update_ledger_entry(
    entry_id: int,
    entry: LedgerEntryUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Update ledger entry"""
    try:
        db_entry = crud_ledger.update_ledger_entry(
            db, entry_id=entry_id, entry_update=entry, owner_id=current_user.id
        )
        if not db_entry:
            raise HTTPException(status_code=404, detail="Ledger entry not found")
        
        # Add customer and user names to response
        entry_dict = db_entry.__dict__.copy()
        entry_dict['customer_name'] = db_entry.customer.name if db_entry.customer else None
        entry_dict['created_by_name'] = db_entry.created_by_user.full_name if db_entry.created_by_user else None
        
        return LedgerEntryResponse(**entry_dict)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{entry_id}")
def delete_ledger_entry(
    entry_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Delete ledger entry"""
    success = crud_ledger.delete_ledger_entry(db, entry_id=entry_id, owner_id=current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Ledger entry not found")
    return {"message": "Ledger entry deleted successfully"}


@router.post("/{entry_id}/upload-image")
def upload_receipt_image(
    entry_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Upload receipt/bill image for ledger entry"""
    # Verify entry exists and belongs to user
    entry = crud_ledger.get_ledger_entry(db, entry_id=entry_id, owner_id=current_user.id)
    if not entry:
        raise HTTPException(status_code=404, detail="Ledger entry not found")
    
    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "image/gif", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Invalid file type. Only images are allowed.")
    
    # Generate unique filename
    file_extension = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = UPLOAD_DIR / unique_filename
    
    # Save file
    try:
        with open(file_path, "wb") as buffer:
            content = file.file.read()
            buffer.write(content)
        
        # Update ledger entry with image path
        crud_ledger.update_ledger_entry(
            db, 
            entry_id=entry_id, 
            entry_update=LedgerEntryUpdate(image_path=str(file_path)),
            owner_id=current_user.id
        )
        
        return {"message": "Image uploaded successfully", "file_path": str(file_path)}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload file: {str(e)}")

