from fastapi import APIRouter, HTTPException, status, Depends
from models.prize import Prize, PrizeResponse
from core.auth import get_current_user, get_current_admin
from core.database import get_db
from utils.prizes import calculate_all_prizes, PRIZE_DISTRIBUTION
from utils.audit import create_audit_log
from typing import List

router = APIRouter(prefix="/prizes", tags=["Prêmios"])

@router.get("/cycle/{cycle_id}", response_model=List[PrizeResponse])
async def get_prizes_by_cycle(cycle_id: str, current_user: dict = Depends(get_current_user)):
    """Lista prêmios de um ciclo"""
    db = await get_db()
    
    prizes = await db.prizes.find(
        {"cycle_id": cycle_id},
        {"_id": 0}
    ).to_list(None)
    
    return [PrizeResponse(**p) for p in prizes]

@router.get("/cycle/{cycle_id}/info")
async def get_prizes_info(cycle_id: str, current_user: dict = Depends(get_current_user)):
    """Retorna informações dos prêmios (valores calculados)"""
    db = await get_db()
    
    # Busca ciclo
    cycle = await db.cycles.find_one({"id": cycle_id}, {"_id": 0})
    if not cycle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ciclo não encontrado"
        )
    
    mlp = cycle.get("mlp_value", 0)
    
    # Calcula valores de cada prêmio
    prizes_info = []
    for prize_type, info in PRIZE_DISTRIBUTION.items():
        amount = mlp * (info["percentage"] / 100)
        prizes_info.append({
            "prize_type": prize_type,
            "name": info["name"],
            "percentage": info["percentage"],
            "amount": round(amount, 2)
        })
    
    # Busca prêmios já distribuídos
    awarded_prizes = await db.prizes.find(
        {"cycle_id": cycle_id},
        {"_id": 0}
    ).to_list(None)
    
    # Mapeia vencedores
    winners_map = {}
    for prize in awarded_prizes:
        winners_map[prize["prize_type"]] = {
            "winner_nickname": prize.get("winner_nickname", "A definir"),
            "awarded_at": prize.get("awarded_at")
        }
    
    # Adiciona info de vencedores
    for prize in prizes_info:
        winner_info = winners_map.get(prize["prize_type"], {})
        prize["winner_nickname"] = winner_info.get("winner_nickname", "A definir")
        prize["awarded"] = prize["prize_type"] in winners_map
    
    return {
        "cycle_id": cycle_id,
        "mlp_value": mlp,
        "total_collected": cycle.get("total_collected", 0),
        "prizes": prizes_info
    }

@router.post("/cycle/{cycle_id}/calculate")
async def calculate_prizes(
    cycle_id: str,
    current_user: dict = Depends(get_current_admin)
):
    """Calcula e distribui prêmios do ciclo (apenas admin)"""
    db = await get_db()
    
    # Verifica se ciclo existe
    cycle = await db.cycles.find_one({"id": cycle_id}, {"_id": 0})
    if not cycle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ciclo não encontrado"
        )
    
    # Verifica se já foram calculados
    existing_prizes = await db.prizes.find_one({"cycle_id": cycle_id}, {"_id": 0})
    if existing_prizes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Prêmios já foram calculados para este ciclo"
        )
    
    # Calcula prêmios
    prizes = await calculate_all_prizes(cycle_id)
    
    # Log de auditoria
    await create_audit_log(
        event_type="prizes_calculated",
        user_id=current_user["id"],
        details={
            "cycle_id": cycle_id,
            "prizes_count": len(prizes),
            "total_distributed": sum([p.amount for p in prizes])
        }
    )
    
    return {
        "success": True,
        "message": f"{len(prizes)} prêmios calculados e distribuídos",
        "prizes_count": len(prizes)
    }