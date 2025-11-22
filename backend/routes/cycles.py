from fastapi import APIRouter, HTTPException, status, Depends
from models.cycle import Cycle, CycleCreate, CycleResponse
from core.auth import get_current_user, get_current_admin
from core.database import get_db
from typing import List

router = APIRouter(prefix="/cycles", tags=["Ciclos"])

@router.get("/", response_model=List[CycleResponse])
async def list_cycles(current_user: dict = Depends(get_current_user)):
    """Lista todos os ciclos"""
    db = await get_db()
    cycles = await db.cycles.find({}, {"_id": 0}).sort("created_at", -1).to_list(None)
    return [CycleResponse(**c) for c in cycles]

@router.get("/active", response_model=CycleResponse)
async def get_active_cycle(current_user: dict = Depends(get_current_user)):
    """Retorna ciclo ativo"""
    db = await get_db()
    cycle = await db.cycles.find_one({"status": "active"}, {"_id": 0})
    
    if not cycle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nenhum ciclo ativo no momento"
        )
    
    return CycleResponse(**cycle)

@router.get("/{cycle_id}", response_model=CycleResponse)
async def get_cycle(cycle_id: str, current_user: dict = Depends(get_current_user)):
    """Retorna detalhes de um ciclo"""
    db = await get_db()
    cycle = await db.cycles.find_one({"id": cycle_id}, {"_id": 0})
    
    if not cycle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ciclo não encontrado"
        )
    
    return CycleResponse(**cycle)

@router.post("/", response_model=CycleResponse, status_code=status.HTTP_201_CREATED)
async def create_cycle(cycle_data: CycleCreate, current_user: dict = Depends(get_current_admin)):
    """Cria novo ciclo (apenas admin)"""
    db = await get_db()
    
    # Verifica se já existe ciclo ativo
    active_cycle = await db.cycles.find_one({"status": "active"}, {"_id": 0})
    if active_cycle:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Já existe um ciclo ativo"
        )
    
    cycle = Cycle(**cycle_data.model_dump())
    await db.cycles.insert_one(cycle.model_dump())
    
    return CycleResponse(**cycle.model_dump())

@router.put("/{cycle_id}", response_model=CycleResponse)
async def update_cycle(
    cycle_id: str,
    status_update: str = None,
    current_user: dict = Depends(get_current_admin)
):
    """Atualiza ciclo (apenas admin)"""
    db = await get_db()
    
    cycle = await db.cycles.find_one({"id": cycle_id}, {"_id": 0})
    if not cycle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ciclo não encontrado"
        )
    
    update_data = {}
    if status_update:
        update_data["status"] = status_update
    
    if update_data:
        await db.cycles.update_one(
            {"id": cycle_id},
            {"$set": update_data}
        )
    
    updated_cycle = await db.cycles.find_one({"id": cycle_id}, {"_id": 0})
    return CycleResponse(**updated_cycle)

@router.post("/{cycle_id}/update-stats")
async def update_cycle_stats(cycle_id: str, current_user: dict = Depends(get_current_admin)):
    """Atualiza estatísticas do ciclo (total arrecadado, MLP, participantes)"""
    db = await get_db()
    
    # Conta cotas pagas
    paid_quotas = await db.quotas.count_documents({
        "cycle_id": cycle_id,
        "payment_status": "paid",
        "is_active": True
    })
    
    # Calcula total arrecadado
    cycle = await db.cycles.find_one({"id": cycle_id}, {"_id": 0})
    if not cycle:
        raise HTTPException(status_code=404, detail="Ciclo não encontrado")
    
    total_collected = paid_quotas * cycle["quota_price"]
    mlp = total_collected * 0.85  # 85% para prêmios
    
    # Conta participantes únicos
    pipeline = [
        {"$match": {"cycle_id": cycle_id, "payment_status": "paid", "is_active": True}},
        {"$group": {"_id": "$user_id"}},
        {"$count": "total"}
    ]
    result = await db.quotas.aggregate(pipeline).to_list(1)
    total_participants = result[0]["total"] if result else 0
    
    # Atualiza ciclo
    await db.cycles.update_one(
        {"id": cycle_id},
        {"$set": {
            "total_collected": total_collected,
            "mlp_value": mlp,
            "quotas_sold": paid_quotas,
            "total_participants": total_participants
        }}
    )
    
    return {
        "success": True,
        "total_collected": total_collected,
        "mlp_value": mlp,
        "quotas_sold": paid_quotas,
        "total_participants": total_participants
    }