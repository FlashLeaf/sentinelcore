from sqlalchemy import Column, Integer, String, LargeBinary, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()


class Memory(Base):
    """Encrypted memory storage with policy binding."""
    __tablename__ = "memories"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(255), index=True, nullable=False)
    content_encrypted = Column(LargeBinary, nullable=False)  # AES-256-GCM encrypted
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    ttl_hours = Column(Integer, nullable=False)
    policy_tag = Column(String(100), nullable=False, default="default")
    
    def is_expired(self) -> bool:
        """Check if memory has expired based on TTL."""
        from datetime import timedelta
        expiry_time = self.created_at + timedelta(hours=self.ttl_hours)
        return datetime.utcnow() > expiry_time


class AuditLog(Base):
    """Audit trail for all requests and policy decisions."""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(255), index=True, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    request_type = Column(String(50), nullable=False)  # chat, forget, etc.
    prompt = Column(Text, nullable=True)
    response = Column(Text, nullable=True)
    policy_applied = Column(String(100), nullable=False)
    redactions_made = Column(Text, nullable=True)  # JSON string of redaction details
    policy_violations = Column(Text, nullable=True)  # JSON string of violations
    success = Column(Boolean, default=True)


class User(Base):
    """User management for access control."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(255), unique=True, index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    last_active = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
