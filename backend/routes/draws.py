from fastapi import APIRouter, HTTPException, status, Depends
from models.draw import Draw, DrawCreate, DrawResponse
from core.auth import get_current_user, get_current_admin
from core.database import get_db
from utils.quina_api import fetch_quina_results
from utils.scoring import calculate_score_for_quota, calculate_unique_hits
from utils.audit import create_audit_log
from typing import List
from datetime import datetime

router = APIRouter(prefix="/draws", tags=["Sorteios"])

@router.get("/cycle/{cycle_id}", response_model=List[DrawResponse])
async def get_draws_by_cycle(cycle_id: str, current_user: dict = Depends(get_current_user)):
    """Lista sorteios de um ciclo"""
    db = await get_db()
    
    draws = await db.draws.find(
        {"cycle_id": cycle_id},
        {"_id": 0}
    ).sort("draw_number", 1).to_list(None)
    
    return [DrawResponse(**d) for d in draws]

@router.get("/{draw_id}", response_model=DrawResponse)
async def get_draw(draw_id: str, current_user: dict = Depends(get_current_user)):
    """Retorna detalhes de um sorteio"""
    db = await get_db()
    
    draw = await db.draws.find_one({"id": draw_id}, {"_id": 0})
    if not draw:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sorteio não encontrado"
        )
    
    return DrawResponse(**draw)

@router.post("/import", status_code=status.HTTP_201_CREATED)
async def import_draw_from_quina(
    cycle_id: str,
    contest_number: int,
    draw_number: int,
    current_user: dict = Depends(get_current_admin)
):
    """Importa resultado da API da Quina (apenas admin)"""
    db = await get_db()
    
    # Verifica se ciclo existe
    cycle = await db.cycles.find_one({"id": cycle_id}, {"_id": 0})
    if not cycle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ciclo não encontrado"
        )
    
    # Verifica se sorteio já existe
    existing_draw = await db.draws.find_one({
        "cycle_id": cycle_id,
        "contest_number": contest_number
    }, {"_id": 0})
    
    if existing_draw:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sorteio já importado"
        )
    
    # Busca resultado da API
    result = await fetch_quina_results(contest_number)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=result.get("error", "Erro ao buscar resultado")
        )
    
    # Cria sorteio
    draw = Draw(
        cycle_id=cycle_id,
        draw_number=draw_number,
        contest_number=contest_number,
        draw_date=datetime.fromisoformat(result["draw_date"]) if isinstance(result["draw_date"], str) else result["draw_date"],
        winning_numbers=result["winning_numbers"]
    )
    
    await db.draws.insert_one(draw.model_dump())
    
    # Log de auditoria
    await create_audit_log(
        event_type="draw_imported",
        user_id=current_user["id"],
        details={
            "draw_id": draw.id,
            "cycle_id": cycle_id,
            "contest_number": contest_number,
            "winning_numbers": draw.winning_numbers
        }
    )
    
    return {
        "success": True,
        "draw_id": draw.id,
        "message": "Sorteio importado com sucesso"
    }

@router.post("/{draw_id}/process")
async def process_draw_scores(
    draw_id: str,
    current_user: dict = Depends(get_current_admin)
):
    """Processa pontuações de todas as cotas para um sorteio (apenas admin)"""
    db = await get_db()
    
    # Busca sorteio
    draw = await db.draws.find_one({"id": draw_id}, {"_id": 0})
    if not draw:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sorteio não encontrado"
        )
    
    if draw["is_processed"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sorteio já foi processado"
        )
    
    # Busca todas as cotas pagas do ciclo com números escolhidos
    quotas = await db.quotas.find({
        "cycle_id": draw["cycle_id"],
        "payment_status": "paid",
        "is_active": True,
        "numbers": {"$exists": True, "$ne": []}
    }, {"_id": 0}).to_list(None)
    
    if not quotas:
        return {
            "success": True,
            "message": "Nenhuma cota para processar",
            "processed_count": 0
        }
    
    # Processa cada cota
    processed_count = 0
    for quota in quotas:
        await calculate_score_for_quota(
            quota_id=quota["id"],
            draw_id=draw_id,
            quota_numbers=quota["numbers"],
            winning_numbers=draw["winning_numbers"]
        )
        
        # Atualiza acertos únicos
        await calculate_unique_hits(quota["id"], draw["cycle_id"])
        
        processed_count += 1
    
    # Marca sorteio como processado
    await db.draws.update_one(
        {"id": draw_id},
        {"$set": {
            "is_processed": True,
            "processed_at": datetime.utcnow()
        }}
    )
    
    # Log de auditoria
    await create_audit_log(
        event_type="draw_processed",
        user_id=current_user["id"],
        details={
            "draw_id": draw_id,
            "cycle_id": draw["cycle_id"],
            "processed_quotas": processed_count
        }
    )
    
    return {
        "success": True,
        "message": f"Sorteio processado. {processed_count} cotas calculadas.",
        "processed_count": processed_count
    }