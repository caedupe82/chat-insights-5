from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid

class PaymentBase(BaseModel):
    quota_id: str
    user_id: str
    amount: float

class PaymentCreate(PaymentBase):
    pix_proof_filename: str
    payer_name: str
    transaction_time: datetime

class PaymentValidate(BaseModel):
    validation_status: str  # approved, rejected
    admin_notes: Optional[str] = None

class Payment(PaymentBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    pix_proof_url: str
    payer_name: str
    transaction_time: datetime
    auth_code: Optional[str] = None
    validation_status: str = "pending"  # pending, approved, rejected
    validated_at: Optional[datetime] = None
    validated_by: Optional[str] = None
    admin_notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)