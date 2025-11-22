from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from datetime import datetime
import uuid

class QuotaBase(BaseModel):
    cycle_id: str
    user_id: str

class QuotaCreate(QuotaBase):
    pass

class QuotaUpdate(BaseModel):
    numbers: List[int] = Field(..., min_length=20, max_length=20)
    
    @field_validator('numbers')
    @classmethod
    def validate_numbers(cls, v):
        # Verificar se todos os números estão entre 1 e 80
        if not all(1 <= num <= 80 for num in v):
            raise ValueError('Todos os números devem estar entre 1 e 80')
        # Verificar se não há duplicatas
        if len(v) != len(set(v)):
            raise ValueError('Não pode haver números duplicados')
        return v

class Quota(QuotaBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    numbers: List[int] = Field(default_factory=list)
    purchase_date: datetime = Field(default_factory=datetime.utcnow)
    payment_status: str = "pending"  # pending, paid, rejected, cancelled
    is_active: bool = True
    total_points: int = 0
    unique_hits: int = 0
    numbers_saved_at: Optional[datetime] = None
    numbers_altered_at: Optional[datetime] = None

class QuotaResponse(Quota):
    user_nickname: Optional[str] = None