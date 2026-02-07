"""Audit log API endpoints."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta

from backend.database import get_db
from backend.models import AuditLog


router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("/logs")
async def get_audit_logs(
    user_id: Optional[str] = None,
    limit: int = Query(default=100, le=1000),
    db: Session = Depends(get_db)
):
    """
    Retrieve audit logs.
    
    Args:
        user_id: Filter by user (optional)
        limit: Maximum number of logs to return
    """
    query = db.query(AuditLog).order_by(AuditLog.timestamp.desc())
    
    if user_id:
        query = query.filter(AuditLog.user_id == user_id)
    
    logs = query.limit(limit).all()
    
    return {
        "count": len(logs),
        "logs": [
            {
                "id": log.id,
                "user_id": log.user_id,
                "timestamp": log.timestamp.isoformat(),
                "request_type": log.request_type,
                "policy_applied": log.policy_applied,
                "redactions_made": log.redactions_made,
                "policy_violations": log.policy_violations,
                "success": log.success
            }
            for log in logs
        ]
    }


@router.get("/stats")
async def get_audit_stats(db: Session = Depends(get_db)):
    """Get audit statistics."""
    # Last 24 hours
    since = datetime.utcnow() - timedelta(hours=24)
    
    total_requests = db.query(AuditLog).filter(AuditLog.timestamp >= since).count()
    successful_requests = db.query(AuditLog).filter(
        AuditLog.timestamp >= since,
        AuditLog.success == True
    ).count()
    
    # Count redactions
    logs_with_redactions = db.query(AuditLog).filter(
        AuditLog.timestamp >= since,
        AuditLog.redactions_made.isnot(None)
    ).all()
    
    total_redactions = sum(
        len(eval(log.redactions_made)) if log.redactions_made else 0
        for log in logs_with_redactions
    )
    
    return {
        "period": "last_24_hours",
        "total_requests": total_requests,
        "successful_requests": successful_requests,
        "failed_requests": total_requests - successful_requests,
        "total_redactions": total_redactions
    }
