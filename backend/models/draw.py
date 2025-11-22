from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid

class DrawBase(BaseModel):
    cycle_id: str
    draw_number: int  # 1 to 20
    contest_number: int  # Número do concurso da Quina
    draw_date: datetime
    winning_numbers: List[int] = Field(..., min_length=5, max_length=5)

class DrawCreate(DrawBase):
    pass

class Draw(DrawBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    is_processed: bool = False
    processed_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class DrawResponse(Draw):
    pass

from typing import Optional