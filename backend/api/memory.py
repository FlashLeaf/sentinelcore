"""Memory management API endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
import json

from backend.database import get_db
from backend.models import AuditLog
from backend.memory.store import memory_store


router = APIRouter(prefix="/memory", tags=["memory"])


class ForgetResponse(BaseModel):
    status: str
    deleted_count: int
    user_id: str


@router.delete("/forget", response_model=ForgetResponse)
async def forget_me(user_id: str, db: Session = Depends(get_db)):
    """
    Implement "forget me" - delete all user data.
    
    This is the core user rights feature that runs inside TEE.
    """
    # Delete all memories
    deleted_count = memory_store.forget_user(db, user_id)
    
    # Log deletion in audit trail
    audit_log = AuditLog(
        user_id=user_id,
        request_type="forget_me",
        policy_applied="user_rights",
        success=True
    )
    db.add(audit_log)
    db.commit()
    
    return ForgetResponse(
        status="deleted",
        deleted_count=deleted_count,
        user_id=user_id
    )


@router.get("/stats/{user_id}")
async def get_stats(user_id: str, db: Session = Depends(get_db)):
    """Get memory statistics for a user."""
    memories = memory_store.get_memories(db, user_id, include_expired=True)
    
    active_count = sum(1 for m in memories if not m["is_expired"])
    expired_count = sum(1 for m in memories if m["is_expired"])
    
    return {
        "user_id": user_id,
        "total_memories": len(memories),
        "active_memories": active_count,
        "expired_memories": expired_count
    }


@router.post("/cleanup")
async def cleanup_expired(db: Session = Depends(get_db)):
    """
    Cleanup expired memories (TTL enforcement).
    
    This would typically run as a background task.
    """
    deleted_count = memory_store.cleanup_expired(db)
    
    return {
        "status": "completed",
        "deleted_count": deleted_count
    }
