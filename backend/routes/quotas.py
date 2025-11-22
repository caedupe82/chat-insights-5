from fastapi import APIRouter, HTTPException, status, Depends
from models.quota import Quota, QuotaCreate, QuotaUpdate, QuotaResponse
from core.auth import get_current_user, get_current_admin
from core.database import get_db
from utils.audit import create_audit_log
from typing import List
from datetime import datetime

router = APIRouter(prefix="/quotas", tags=["Cotas"])

@router.post("/", response_model=QuotaResponse, status_code=status.HTTP_201_CREATED)
async def create_quota(quota_data: QuotaCreate, current_user: dict = Depends(get_current_user)):
    """Compra uma nova cota"""
    db = await get_db()
    
    # Verifica se ciclo existe e está ativo
    cycle = await db.cycles.find_one({"id": quota_data.cycle_id}, {"_id": 0})
    if not cycle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ciclo não encontrado"
        )
    
    if cycle["status"] != "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ciclo não está ativo"
        )
    
    # Cria cota
    quota = Quota(
        cycle_id=quota_data.cycle_id,
        user_id=current_user["id"]
    )
    
    await db.quotas.insert_one(quota.model_dump())
    
    # Log de auditoria
    await create_audit_log(
        event_type="quota_created",
        user_id=current_user["id"],
        quota_id=quota.id,
        details={"cycle_id": quota.cycle_id}
    )
    
    response = QuotaResponse(**quota.model_dump())
    response.user_nickname = current_user["nickname"]
    return response

@router.get("/my", response_model=List[QuotaResponse])
async def get_my_quotas(current_user: dict = Depends(get_current_user)):
    """Lista minhas cotas"""
    db = await get_db()
    
    quotas = await db.quotas.find(
        {"user_id": current_user["id"]},
        {"_id": 0}
    ).sort("purchase_date", -1).to_list(None)
    
    responses = []
    for quota in quotas:
        resp = QuotaResponse(**quota)
        resp.user_nickname = current_user["nickname"]
        responses.append(resp)
    
    return responses

@router.get("/my/cycle/{cycle_id}", response_model=List[QuotaResponse])
async def get_my_quotas_by_cycle(cycle_id: str, current_user: dict = Depends(get_current_user)):
    """Lista minhas cotas de um ciclo específico"""
    db = await get_db()
    
    quotas = await db.quotas.find(
        {"user_id": current_user["id"], "cycle_id": cycle_id},
        {"_id": 0}
    ).sort("purchase_date", -1).to_list(None)
    
    responses = []
    for quota in quotas:
        resp = QuotaResponse(**quota)
        resp.user_nickname = current_user["nickname"]
        responses.append(resp)
    
    return responses

@router.get("/{quota_id}", response_model=QuotaResponse)
async def get_quota(quota_id: str, current_user: dict = Depends(get_current_user)):
    """Retorna detalhes de uma cota"""
    db = await get_db()
    
    quota = await db.quotas.find_one({"id": quota_id}, {"_id": 0})
    if not quota:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cota não encontrada"
        )
    
    # Busca nickname do usuário
    user = await db.users.find_one({"id": quota["user_id"]}, {"_id": 0, "nickname": 1})
    
    response = QuotaResponse(**quota)
    response.user_nickname = user["nickname"] if user else "Desconhecido"
    return response

@router.put("/{quota_id}/numbers", response_model=QuotaResponse)
async def update_quota_numbers(
    quota_id: str,
    numbers_data: QuotaUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Escolhe ou altera os 20 números da cota"""
    db = await get_db()
    
    # Busca cota
    quota = await db.quotas.find_one({"id": quota_id}, {"_id": 0})
    if not quota:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cota não encontrada"
        )
    
    # Verifica se é o dono da cota
    if quota["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não pode alterar esta cota"
        )
    
    # Verifica status de pagamento
    if quota["payment_status"] != "paid":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cota precisa estar paga para escolher números"
        )
    
    # Verifica prazo
    cycle = await db.cycles.find_one({"id": quota["cycle_id"]}, {"_id": 0})
    if cycle and datetime.utcnow() > cycle["alter_deadline"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Prazo para alterar números expirado"
        )
    
    # Atualiza números
    is_alteration = len(quota.get("numbers", [])) > 0
    update_data = {
        "numbers": numbers_data.numbers,
    }
    
    if is_alteration:
        update_data["numbers_altered_at"] = datetime.utcnow()
    else:
        update_data["numbers_saved_at"] = datetime.utcnow()
    
    await db.quotas.update_one(
        {"id": quota_id},
        {"$set": update_data}
    )
    
    # Log de auditoria
    await create_audit_log(
        event_type="numbers_altered" if is_alteration else "numbers_saved",
        user_id=current_user["id"],
        quota_id=quota_id,
        details={
            "numbers": numbers_data.numbers,
            "previous_numbers": quota.get("numbers", [])
        }
    )
    
    updated_quota = await db.quotas.find_one({"id": quota_id}, {"_id": 0})
    response = QuotaResponse(**updated_quota)
    response.user_nickname = current_user["nickname"]
    return response

@router.delete("/{quota_id}")
async def delete_quota(quota_id: str, current_user: dict = Depends(get_current_user)):
    """Exclui cota (apenas se não paga)"""
    db = await get_db()
    
    quota = await db.quotas.find_one({"id": quota_id}, {"_id": 0})
    if not quota:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cota não encontrada"
        )
    
    if quota["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não pode excluir esta cota"
        )
    
    if quota["payment_status"] == "paid":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Não é possível excluir cota paga"
        )
    
    await db.quotas.update_one(
        {"id": quota_id},
        {"$set": {"is_active": False, "payment_status": "cancelled"}}
    )
    
    return {"success": True, "message": "Cota excluída com sucesso"}

@router.get("/cycle/{cycle_id}/all", response_model=List[QuotaResponse])
async def get_all_quotas_by_cycle(cycle_id: str, current_user: dict = Depends(get_current_admin)):
    """Lista todas as cotas de um ciclo (apenas admin)"""
    db = await get_db()
    
    quotas = await db.quotas.find(
        {"cycle_id": cycle_id},
        {"_id": 0}
    ).sort("purchase_date", -1).to_list(None)
    
    # Busca nicknames
    user_ids = list(set([q["user_id"] for q in quotas]))
    users = await db.users.find(
        {"id": {"$in": user_ids}},
        {"_id": 0, "id": 1, "nickname": 1}
    ).to_list(None)
    user_map = {u["id"]: u["nickname"] for u in users}
    
    responses = []
    for quota in quotas:
        resp = QuotaResponse(**quota)
        resp.user_nickname = user_map.get(quota["user_id"], "Desconhecido")
        responses.append(resp)
    
    return responses