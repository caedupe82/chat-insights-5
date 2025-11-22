from pydantic import BaseModel, Field
from typing import List
from datetime import datetime
import uuid

class ScoreBase(BaseModel):
    quota_id: str
    draw_id: str
    points_in_draw: int
    cumulative_points: int
    hits_detail: List[int] = Field(default_factory=list)  # Números que acertou neste sorteio

class ScoreCreate(ScoreBase):
    pass

class Score(ScoreBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=datetime.utcnow)