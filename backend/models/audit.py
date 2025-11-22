from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
import uuid
import hashlib
import json

class AuditLogBase(BaseModel):
    event_type: str  # user_registered, quota_created, payment_uploaded, numbers_saved, numbers_altered, draw_processed, prize_awarded
    user_id: Optional[str] = None
    quota_id: Optional[str] = None
    details: Dict[str, Any] = Field(default_factory=dict)

class AuditLogCreate(AuditLogBase):
    pass

class AuditLog(AuditLogBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    hash_sha256: str = ""
    previous_hash: str = "0" * 64  # Hash do log anterior para criar chain
    
    def generate_hash(self) -> str:
        """Gera hash SHA-256 do log"""
        data = {
            "id": self.id,
            "timestamp": self.timestamp.isoformat(),
            "event_type": self.event_type,
            "user_id": self.user_id,
            "quota_id": self.quota_id,
            "details": self.details,
            "previous_hash": self.previous_hash
        }
        json_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(json_str.encode()).hexdigest()