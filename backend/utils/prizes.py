from typing import Dict, List, Optional
from models.prize import Prize, PrizeCreate
from core.database import get_db

# Distribuição dos prêmios (% do MLP)
PRIZE_DISTRIBUTION = {
    "principal": {"name": "Prêmio Principal", "percentage": 35.0},
    "segundo_lugar": {"name": "2º Colocado", "percentage": 8.0},
    "pe_frio": {"name": "Pé Frio", "percentage": 2.0},
    "acumulado_20": {"name": "Acumulado 20 Pontos", "percentage": 20.0},
    "dez_pontos": {"name": "10 Pontos", "percentage": 10.0},
    "decimo_terceiro": {"name": "Décimo Terceiro", "percentage": 10.0},
    "quina_primeiro": {"name": "Quina 1º Sorteio", "percentage": 10.0}
}

async def calculate_all_prizes(cycle_id: str) -> List[Prize]:
    """Calcula todos os prêmios do ciclo
    
    Args:
        cycle_id: ID do ciclo
    
    Returns:
        Lista de prêmios calculados
    """
    db = await get_db()
    prizes = []
    
    # Busca ciclo
    cycle = await db.cycles.find_one({"id": cycle_id}, {"_id": 0})
    if not cycle:
        return prizes
    
    mlp = cycle["mlp_value"]
    
    # Busca todas as cotas pagas do ciclo com pontuações
    quotas = await db.quotas.find(
        {"cycle_id": cycle_id, "payment_status": "paid", "is_active": True},
        {"_id": 0}
    ).to_list(None)
    
    if not quotas:
        return prizes
    
    # Busca apelidos dos usuários
    user_ids = [q["user_id"] for q in quotas]
    users = await db.users.find(
        {"id": {"$in": user_ids}},
        {"_id": 0, "id": 1, "nickname": 1}
    ).to_list(None)
    user_map = {u["id"]: u["nickname"] for u in users}
    
    # Adiciona nickname nas cotas
    for quota in quotas:
        quota["nickname"] = user_map.get(quota["user_id"], "Desconhecido")
    
    # Ordena por pontuação
    quotas_sorted = sorted(quotas, key=lambda x: x["total_points"], reverse=True)
    
    # 1. PRÊMIO PRINCIPAL - Maior pontuação
    if quotas_sorted:
        winner = quotas_sorted[0]
        prizes.append(await create_prize(
            cycle_id, "principal", mlp, winner
        ))
    
    # 2. SEGUNDO LUGAR - Segunda maior pontuação
    if len(quotas_sorted) > 1:
        winner = quotas_sorted[1]
        prizes.append(await create_prize(
            cycle_id, "segundo_lugar", mlp, winner
        ))
    
    # 3. PÉ FRIO - Menor pontuação
    if quotas_sorted:
        winner = quotas_sorted[-1]
        prizes.append(await create_prize(
            cycle_id, "pe_frio", mlp, winner
        ))
    
    # 4. ACUMULADO 20 PONTOS - Primeiro a atingir 20 pontos
    winner = await find_first_to_reach_points(cycle_id, 20)
    if winner:
        prizes.append(await create_prize(
            cycle_id, "acumulado_20", mlp, winner
        ))
    
    # 5. 10 PONTOS - Primeiro a atingir 10 pontos
    winner = await find_first_to_reach_points(cycle_id, 10)
    if winner:
        prizes.append(await create_prize(
            cycle_id, "dez_pontos", mlp, winner
        ))
    
    # 6. DÉCIMO TERCEIRO - Quina entre 7º e 19º sorteio
    winner = await find_decimo_terceiro_winner(cycle_id)
    if winner:
        prizes.append(await create_prize(
            cycle_id, "decimo_terceiro", mlp, winner
        ))
    
    # 7. QUINA 1º SORTEIO - Quina no primeiro sorteio
    winner = await find_quina_first_draw_winner(cycle_id)
    if winner:
        prizes.append(await create_prize(
            cycle_id, "quina_primeiro", mlp, winner
        ))
    
    return prizes

async def create_prize(
    cycle_id: str,
    prize_type: str,
    mlp: float,
    winner_quota: Dict
) -> Prize:
    """Cria um prêmio"""
    db = await get_db()
    
    prize_info = PRIZE_DISTRIBUTION[prize_type]
    amount = mlp * (prize_info["percentage"] / 100)
    
    prize = Prize(
        cycle_id=cycle_id,
        prize_type=prize_type,
        amount=amount,
        percentage=prize_info["percentage"],
        winner_quota_id=winner_quota["id"],
        winner_user_id=winner_quota["user_id"],
        winner_nickname=winner_quota.get("nickname", "Desconhecido")
    )
    
    await db.prizes.insert_one(prize.model_dump())
    return prize

async def find_first_to_reach_points(cycle_id: str, target_points: int) -> Optional[Dict]:
    """Encontra primeira cota a atingir X pontos"""
    db = await get_db()
    
    # Busca scores que atingiram ou ultrapassaram o target
    scores = await db.scores.find(
        {"cumulative_points": {"$gte": target_points}},
        {"_id": 0}
    ).sort("created_at", 1).to_list(None)
    
    if not scores:
        return None
    
    first_score = scores[0]
    quota = await db.quotas.find_one(
        {"id": first_score["quota_id"]},
        {"_id": 0}
    )
    
    if quota and quota["cycle_id"] == cycle_id:
        user = await db.users.find_one({"id": quota["user_id"]}, {"_id": 0, "nickname": 1})
        quota["nickname"] = user["nickname"] if user else "Desconhecido"
        return quota
    
    return None

async def find_decimo_terceiro_winner(cycle_id: str) -> Optional[Dict]:
    """Encontra vencedor do Décimo Terceiro (Quina entre 7º e 19º sorteio)"""
    db = await get_db()
    
    # Busca sorteios entre 7 e 19
    draws = await db.draws.find(
        {"cycle_id": cycle_id, "draw_number": {"$gte": 7, "$lte": 19}},
        {"_id": 0}
    ).sort("draw_number", 1).to_list(None)
    
    for draw in draws:
        # Busca scores com 5 acertos (quina) neste sorteio
        scores = await db.scores.find(
            {"draw_id": draw["id"], "points_in_draw": 5},
            {"_id": 0}
        ).sort("created_at", 1).to_list(None)
        
        if scores:
            first_score = scores[0]
            quota = await db.quotas.find_one({"id": first_score["quota_id"]}, {"_id": 0})
            if quota:
                user = await db.users.find_one({"id": quota["user_id"]}, {"_id": 0, "nickname": 1})
                quota["nickname"] = user["nickname"] if user else "Desconhecido"
                return quota
    
    # Se ninguém fez quina, pega maior pontuação no 20º sorteio
    draw_20 = await db.draws.find_one(
        {"cycle_id": cycle_id, "draw_number": 20},
        {"_id": 0}
    )
    
    if draw_20:
        scores = await db.scores.find(
            {"draw_id": draw_20["id"]},
            {"_id": 0}
        ).sort("cumulative_points", -1).to_list(None)
        
        if scores:
            first_score = scores[0]
            quota = await db.quotas.find_one({"id": first_score["quota_id"]}, {"_id": 0})
            if quota:
                user = await db.users.find_one({"id": quota["user_id"]}, {"_id": 0, "nickname": 1})
                quota["nickname"] = user["nickname"] if user else "Desconhecido"
                return quota
    
    return None

async def find_quina_first_draw_winner(cycle_id: str) -> Optional[Dict]:
    """Encontra vencedor da Quina no 1º sorteio"""
    db = await get_db()
    
    # Busca primeiro sorteio
    draw = await db.draws.find_one(
        {"cycle_id": cycle_id, "draw_number": 1},
        {"_id": 0}
    )
    
    if not draw:
        return None
    
    # Busca scores com 5 acertos
    scores = await db.scores.find(
        {"draw_id": draw["id"], "points_in_draw": 5},
        {"_id": 0}
    ).sort("created_at", 1).to_list(None)
    
    if scores:
        first_score = scores[0]
        quota = await db.quotas.find_one({"id": first_score["quota_id"]}, {"_id": 0})
        if quota:
            user = await db.users.find_one({"id": quota["user_id"]}, {"_id": 0, "nickname": 1})
            quota["nickname"] = user["nickname"] if user else "Desconhecido"
            return quota
    
    return None