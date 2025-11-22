from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid

class PrizeBase(BaseModel):
    cycle_id: str
    prize_type: str  # principal, segundo_lugar, pe_frio, acumulado_20, dez_pontos, decimo_terceiro, quina_primeiro
    amount: float
    percentage: float

class PrizeCreate(PrizeBase):
    winner_quota_id: Optional[str] = None
    winner_user_id: Optional[str] = None

class Prize(PrizeBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    winner_quota_id: Optional[str] = None
    winner_user_id: Optional[str] = None
    winner_nickname: Optional[str] = None
    awarded_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PrizeResponse(Prize):
    pass