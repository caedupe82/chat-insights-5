from models.audit import AuditLog, AuditLogCreate
from core.database import get_db
from typing import Optional, Dict, Any

async def create_audit_log(
    event_type: str,
    user_id: Optional[str] = None,
    quota_id: Optional[str] = None,
    details: Dict[str, Any] = None
) -> AuditLog:
    """Cria log de auditoria com hash SHA-256"""
    db = await get_db()
    
    # Busca o último log para obter o hash anterior
    last_log = await db.audit_logs.find_one(
        {},
        {"_id": 0, "hash_sha256": 1},
        sort=[("timestamp", -1)]
    )
    
    previous_hash = last_log["hash_sha256"] if last_log else "0" * 64
    
    # Cria novo log
    audit_log = AuditLog(
        event_type=event_type,
        user_id=user_id,
        quota_id=quota_id,
        details=details or {},
        previous_hash=previous_hash
    )
    
    # Gera hash
    audit_log.hash_sha256 = audit_log.generate_hash()
    
    # Salva no banco
    await db.audit_logs.insert_one(audit_log.model_dump())
    
    return audit_log

async def verify_audit_chain() -> Dict[str, Any]:
    """Verifica integridade da cadeia de auditoria"""
    db = await get_db()
    
    logs = await db.audit_logs.find({}, {"_id": 0}).sort("timestamp", 1).to_list(None)
    
    if not logs:
        return {"valid": True, "message": "Nenhum log encontrado"}
    
    for i, log in enumerate(logs):
        # Recria o log para verificar hash
        audit_log = AuditLog(**log)
        expected_hash = audit_log.generate_hash()
        
        if audit_log.hash_sha256 != expected_hash:
            return {
                "valid": False,
                "message": f"Hash inválido no log {i+1}",
                "log_id": audit_log.id
            }
        
        # Verifica encadeamento (exceto primeiro log)
        if i > 0:
            previous_log = logs[i-1]
            if audit_log.previous_hash != previous_log["hash_sha256"]:
                return {
                    "valid": False,
                    "message": f"Cadeia quebrada no log {i+1}",
                    "log_id": audit_log.id
                }
    
    return {
        "valid": True,
        "message": f"Cadeia de auditoria íntegra ({len(logs)} logs)"
    }