from fastapi import APIRouter, HTTPException, status, Depends
from core.auth import get_current_user
from core.database import get_db
from typing import List, Dict, Any

router = APIRouter(prefix="/ranking", tags=["Ranking"])

@router.get("/cycle/{cycle_id}")
async def get_ranking(cycle_id: str, current_user: dict = Depends(get_current_user)):
    """Retorna ranking do ciclo"""
    db = await get_db()
    
    # Busca todas as cotas pagas do ciclo
    quotas = await db.quotas.find({
        "cycle_id": cycle_id,
        "payment_status": "paid",
        "is_active": True
    }, {"_id": 0}).to_list(None)
    
    if not quotas:
        return {"ranking": [], "message": "Nenhuma cota encontrada"}
    
    # Busca nicknames dos usuários
    user_ids = list(set([q["user_id"] for q in quotas]))
    users = await db.users.find(
        {"id": {"$in": user_ids}},
        {"_id": 0, "id": 1, "nickname": 1}
    ).to_list(None)
    user_map = {u["id"]: u["nickname"] for u in users}
    
    # Monta ranking
    ranking_data = []
    for quota in quotas:
        ranking_data.append({
            "quota_id": quota["id"],
            "user_id": quota["user_id"],
            "nickname": user_map.get(quota["user_id"], "Desconhecido"),
            "numbers": quota.get("numbers", []),
            "total_points": quota.get("total_points", 0),
            "unique_hits": quota.get("unique_hits", 0)
        })
    
    # Ordena por pontuação (decrescente)
    ranking_data.sort(key=lambda x: x["total_points"], reverse=True)
    
    # Adiciona posição
    for idx, item in enumerate(ranking_data, 1):
        item["position"] = idx
    
    return {"ranking": ranking_data}

@router.get("/cycle/{cycle_id}/transparency")
async def get_transparency_data(cycle_id: str, current_user: dict = Depends(get_current_user)):
    """Retorna dados completos de transparência (todos os números e acertos)"""
    db = await get_db()
    
    # Busca cotas
    quotas = await db.quotas.find({
        "cycle_id": cycle_id,
        "payment_status": "paid",
        "is_active": True
    }, {"_id": 0}).to_list(None)
    
    if not quotas:
        return {"transparency": [], "draws": []}
    
    # Busca sorteios do ciclo
    draws = await db.draws.find(
        {"cycle_id": cycle_id},
        {"_id": 0}
    ).sort("draw_number", 1).to_list(None)
    
    # Para cada cota, busca quais números acertou
    quota_ids = [q["id"] for q in quotas]
    scores = await db.scores.find(
        {"quota_id": {"$in": quota_ids}},
        {"_id": 0}
    ).to_list(None)
    
    # Mapeia scores por quota
    scores_by_quota = {}
    for score in scores:
        if score["quota_id"] not in scores_by_quota:
            scores_by_quota[score["quota_id"]] = []
        scores_by_quota[score["quota_id"]].append(score)
    
    # Busca nicknames
    user_ids = list(set([q["user_id"] for q in quotas]))
    users = await db.users.find(
        {"id": {"$in": user_ids}},
        {"_id": 0, "id": 1, "nickname": 1}
    ).to_list(None)
    user_map = {u["id"]: u["nickname"] for u in users}
    
    # Calcula quais números cada cota acertou ao longo de TODOS os sorteios
    transparency_data = []
    for quota in quotas:
        quota_scores = scores_by_quota.get(quota["id"], [])
        
        # Coleta todos os números acertados (set para evitar duplicatas)
        all_hits = set()
        for score in quota_scores:
            all_hits.update(score.get("hits_detail", []))
        
        # Marca cada número como acertado ou não
        numbers_status = []
        for num in quota.get("numbers", []):
            numbers_status.append({
                "number": num,
                "hit": num in all_hits  # True = verde, False = cinza
            })
        
        transparency_data.append({
            "quota_id": quota["id"],
            "nickname": user_map.get(quota["user_id"], "Desconhecido"),
            "numbers_status": numbers_status,
            "total_points": quota.get("total_points", 0),
            "unique_hits": quota.get("unique_hits", 0)
        })
    
    # Ordena por pontuação
    transparency_data.sort(key=lambda x: x["total_points"], reverse=True)
    
    # Adiciona posição
    for idx, item in enumerate(transparency_data, 1):
        item["position"] = idx
    
    return {
        "transparency": transparency_data,
        "draws": draws
    }

@router.get("/my")
async def get_my_ranking(current_user: dict = Depends(get_current_user)):
    """Retorna ranking das minhas cotas em todos os ciclos"""
    db = await get_db()
    
    # Busca minhas cotas
    quotas = await db.quotas.find(
        {"user_id": current_user["id"], "payment_status": "paid"},
        {"_id": 0}
    ).to_list(None)
    
    if not quotas:
        return {"my_quotas": []}
    
    # Busca ciclos
    cycle_ids = list(set([q["cycle_id"] for q in quotas]))
    cycles = await db.cycles.find(
        {"id": {"$in": cycle_ids}},
        {"_id": 0, "id": 1, "cycle_number": 1, "month_reference": 1}
    ).to_list(None)
    cycle_map = {c["id"]: c for c in cycles}
    
    my_ranking = []
    for quota in quotas:
        cycle = cycle_map.get(quota["cycle_id"], {})
        my_ranking.append({
            "quota_id": quota["id"],
            "cycle_number": cycle.get("cycle_number", 0),
            "month_reference": cycle.get("month_reference", ""),
            "numbers": quota.get("numbers", []),
            "total_points": quota.get("total_points", 0),
            "unique_hits": quota.get("unique_hits", 0),
            "payment_status": quota["payment_status"]
        })
    
    # Ordena por ciclo (mais recente primeiro)
    my_ranking.sort(key=lambda x: x["cycle_number"], reverse=True)
    
    return {"my_quotas": my_ranking}