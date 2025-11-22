from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid

class CycleBase(BaseModel):
    cycle_number: int
    month_reference: str  # Ex: "Janeiro 2024"
    start_date: datetime
    end_date: datetime
    picks_deadline: datetime
    alter_deadline: datetime
    first_draw_date: datetime
    quota_price: float = 50.0
    status: str = "upcoming"  # upcoming, active, completed

class CycleCreate(CycleBase):
    pass

class Cycle(CycleBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    total_collected: float = 0.0
    mlp_value: float = 0.0  # 85% do total_collected
    total_participants: int = 0
    quotas_sold: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

class CycleResponse(Cycle):
    pass