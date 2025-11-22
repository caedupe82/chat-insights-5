from typing import List, Dict, Set
from models.score import Score, ScoreCreate
from core.database import get_db

async def calculate_score_for_quota(
    quota_id: str,
    draw_id: str,
    quota_numbers: List[int],
    winning_numbers: List[int]
) -> Score:
    """Calcula pontuação de uma cota em um sorteio
    
    Args:
        quota_id: ID da cota
        draw_id: ID do sorteio
        quota_numbers: 20 números da cota
        winning_numbers: 5 números sorteados
    
    Returns:
        Score com a pontuação calculada
    """
    db = await get_db()
    
    # Calcula acertos (cada número acertado = 1 ponto)
    hits = [num for num in quota_numbers if num in winning_numbers]
    points_in_draw = len(hits)
    
    # Busca pontuação acumulada anterior
    previous_scores = await db.scores.find(
        {"quota_id": quota_id},
        {"_id": 0, "cumulative_points": 1}
    ).sort("created_at", -1).limit(1).to_list(1)
    
    previous_cumulative = previous_scores[0]["cumulative_points"] if previous_scores else 0
    cumulative_points = previous_cumulative + points_in_draw
    
    # Cria score
    score = Score(
        quota_id=quota_id,
        draw_id=draw_id,
        points_in_draw=points_in_draw,
        cumulative_points=cumulative_points,
        hits_detail=hits
    )
    
    # Salva no banco
    await db.scores.insert_one(score.model_dump())
    
    # Atualiza total_points na cota
    await db.quotas.update_one(
        {"id": quota_id},
        {"$set": {"total_points": cumulative_points}}
    )
    
    return score

async def calculate_unique_hits(quota_id: str, cycle_id: str) -> int:
    """Calcula quantos números DIFERENTES a cota acertou ao longo do ciclo
    
    Args:
        quota_id: ID da cota
        cycle_id: ID do ciclo
    
    Returns:
        Número de acertos únicos
    """
    db = await get_db()
    
    # Busca todos os scores da cota neste ciclo
    scores = await db.scores.find(
        {"quota_id": quota_id},
        {"_id": 0, "hits_detail": 1}
    ).to_list(None)
    
    # Coleta todos os números acertados (sem repetição)
    all_hits: Set[int] = set()
    for score in scores:
        all_hits.update(score.get("hits_detail", []))
    
    unique_hits_count = len(all_hits)
    
    # Atualiza na cota
    await db.quotas.update_one(
        {"id": quota_id},
        {"$set": {"unique_hits": unique_hits_count}}
    )
    
    return unique_hits_count