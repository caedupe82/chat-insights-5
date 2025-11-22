from fastapi import APIRouter, HTTPException, status, Depends
from core.auth import get_current_user, get_current_admin
from core.database import get_db
from utils.audit import verify_audit_chain
from typing import List

router = APIRouter(prefix="/audit", tags=["Auditoria"])

@router.get("/logs")
async def get_audit_logs(
    limit: int = 100,
    current_user: dict = Depends(get_current_admin)
):
    """Lista logs de auditoria (apenas admin)"""
    db = await get_db()
    
    logs = await db.audit_logs.find(
        {},
        {"_id": 0}
    ).sort("timestamp", -1).limit(limit).to_list(limit)
    
    return {"logs": logs, "count": len(logs)}

@router.get("/logs/{log_id}")
async def get_log_details(
    log_id: str,
    current_user: dict = Depends(get_current_admin)
):
    """Retorna detalhes de um log específico"""
    db = await get_db()
    
    log = await db.audit_logs.find_one({"id": log_id}, {"_id": 0})
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Log não encontrado"
        )
    
    return log

@router.get("/verify")
async def verify_integrity(current_user: dict = Depends(get_current_admin)):
    """Verifica integridade da cadeia de auditoria"""
    result = await verify_audit_chain()
    return result

@router.get("/user/{user_id}/activity")
async def get_user_activity(
    user_id: str,
    limit: int = 50,
    current_user: dict = Depends(get_current_admin)
):
    """Lista atividades de um usuário"""
    db = await get_db()
    
    logs = await db.audit_logs.find(
        {"user_id": user_id},
        {"_id": 0}
    ).sort("timestamp", -1).limit(limit).to_list(limit)
    
    return {"user_id": user_id, "activities": logs, "count": len(logs)}

@router.get("/quota/{quota_id}/history")
async def get_quota_history(
    quota_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Lista histórico de uma cota"""
    db = await get_db()
    
    # Verifica se usuário é dono da cota ou admin
    quota = await db.quotas.find_one({"id": quota_id}, {"_id": 0})
    if not quota:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cota não encontrada"
        )
    
    if quota["user_id"] != current_user["id"] and current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado"
        )
    
    logs = await db.audit_logs.find(
        {"quota_id": quota_id},
        {"_id": 0}
    ).sort("timestamp", 1).to_list(None)
    
    return {"quota_id": quota_id, "history": logs, "count": len(logs)}