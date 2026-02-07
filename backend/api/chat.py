"""Chat API endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import json

from backend.database import get_db
from backend.models import AuditLog
from backend.memory.store import memory_store
from backend.policy.engine import policy_engine
from backend.filter.pii_detector import pii_detector


router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    user_id: str
    prompt: str


class ChatResponse(BaseModel):
    response: str
    redactions: List[dict]
    policy_applied: str


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Process chat request with policy enforcement and PII redaction.
    
    Flow:
    1. Check policy (blocked keywords)
    2. Load user memories
    3. Generate response (placeholder for now)
    4. Redact PII from response
    5. Store new memory
    6. Log audit trail
    """
    # Step 1: Policy check
    is_allowed, violation_reason = policy_engine.is_allowed(request.prompt)
    if not is_allowed:
        # Log policy violation
        audit_log = AuditLog(
            user_id=request.user_id,
            request_type="chat",
            prompt=request.prompt,
            policy_applied="default",
            policy_violations=json.dumps({"reason": violation_reason}),
            success=False
        )
        db.add(audit_log)
        db.commit()
        
        raise HTTPException(status_code=403, detail=f"Policy violation: {violation_reason}")
    
    # Step 2: Load memories and build RAG context
    from backend.llm.rag import rag_retriever
    memories, context = rag_retriever.retrieve_relevant(db, request.user_id)
    
    # Step 3: Generate response using LLM
    from backend.llm.service import llm_service
    raw_response = llm_service.generate(
        prompt=request.prompt,
        context=context,
        max_tokens=500
    )
    
    # Step 4: Redact PII
    redaction_rules = policy_engine.get_redaction_rules()
    redaction_result = pii_detector.redact_pii(raw_response, redaction_rules)
    
    # Step 5: Store new memory
    ttl = policy_engine.get_ttl()
    conversation_entry = f"User: {request.prompt}\nAssistant: {redaction_result.redacted_text}"
    memory_store.store_memory(
        db=db,
        user_id=request.user_id,
        content=conversation_entry,
        ttl_hours=ttl,
        policy_tag="default"
    )
    
    # Step 6: Log audit
    audit_log = AuditLog(
        user_id=request.user_id,
        request_type="chat",
        prompt=request.prompt,
        response=redaction_result.redacted_text,
        policy_applied="default",
        redactions_made=json.dumps(redaction_result.redactions),
        success=True
    )
    db.add(audit_log)
    db.commit()
    
    return ChatResponse(
        response=redaction_result.redacted_text,
        redactions=redaction_result.redactions,
        policy_applied="default"
    )


@router.get("/history/{user_id}")
async def get_history(user_id: str, db: Session = Depends(get_db)):
    """Get chat history for a user."""
    memories = memory_store.get_memories(db, user_id)
    return {
        "user_id": user_id,
        "memory_count": len(memories),
        "memories": memories
    }
