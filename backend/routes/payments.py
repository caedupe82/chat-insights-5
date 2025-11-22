from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File
from models.payment import Payment, PaymentCreate, PaymentValidate
from core.auth import get_current_user, get_current_admin
from core.database import get_db
from utils.audit import create_audit_log
from typing import List
from datetime import datetime
import os
import uuid

router = APIRouter(prefix="/payments", tags=["Pagamentos"])

UPLOAD_DIR = "/app/backend/uploads/pix_proofs"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_payment_proof(
    quota_id: str,
    payer_name: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """Faz upload do comprovante PIX"""
    db = await get_db()
    
    # Verifica se cota existe e pertence ao usuário
    quota = await db.quotas.find_one({"id": quota_id}, {"_id": 0})
    if not quota:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cota não encontrada"
        )
    
    if quota["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não pode fazer upload para esta cota"
        )
    
    # Verifica se já existe pagamento pendente ou aprovado
    existing_payment = await db.payments.find_one({
        "quota_id": quota_id,
        "validation_status": {"$in": ["pending", "approved"]}
    }, {"_id": 0})
    
    if existing_payment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Já existe um pagamento para esta cota"
        )
    
    # Busca ciclo para obter valor da cota
    cycle = await db.cycles.find_one({"id": quota["cycle_id"]}, {"_id": 0})
    amount = cycle["quota_price"] if cycle else 50.0
    
    # Salva arquivo
    file_extension = file.filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Cria registro de pagamento
    payment = Payment(
        quota_id=quota_id,
        user_id=current_user["id"],
        amount=amount,
        pix_proof_url=f"/uploads/pix_proofs/{filename}",
        payer_name=payer_name,
        transaction_time=datetime.utcnow()
    )
    
    await db.payments.insert_one(payment.model_dump())
    
    # Log de auditoria
    await create_audit_log(
        event_type="payment_uploaded",
        user_id=current_user["id"],
        quota_id=quota_id,
        details={
            "payment_id": payment.id,
            "amount": amount,
            "payer_name": payer_name
        }
    )
    
    return {
        "success": True,
        "payment_id": payment.id,
        "message": "Comprovante enviado com sucesso. Aguarde validação."
    }

@router.get("/my", response_model=List[dict])
async def get_my_payments(current_user: dict = Depends(get_current_user)):
    """Lista meus pagamentos"""
    db = await get_db()
    
    payments = await db.payments.find(
        {"user_id": current_user["id"]},
        {"_id": 0}
    ).sort("created_at", -1).to_list(None)
    
    return payments

@router.put("/{payment_id}/validate")
async def validate_payment(
    payment_id: str,
    validation: PaymentValidate,
    current_user: dict = Depends(get_current_admin)
):
    """Valida ou rejeita pagamento (apenas admin)"""
    db = await get_db()
    
    payment = await db.payments.find_one({"id": payment_id}, {"_id": 0})
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pagamento não encontrado"
        )
    
    # Atualiza pagamento
    await db.payments.update_one(
        {"id": payment_id},
        {"$set": {
            "validation_status": validation.validation_status,
            "validated_at": datetime.utcnow(),
            "validated_by": current_user["id"],
            "admin_notes": validation.admin_notes
        }}
    )
    
    # Atualiza status da cota
    if validation.validation_status == "approved":
        await db.quotas.update_one(
            {"id": payment["quota_id"]},
            {"$set": {"payment_status": "paid"}}
        )
        message = "Pagamento aprovado. Cota ativada!"
    else:
        await db.quotas.update_one(
            {"id": payment["quota_id"]},
            {"$set": {"payment_status": "rejected"}}
        )
        message = "Pagamento rejeitado."
    
    # Log de auditoria
    await create_audit_log(
        event_type="payment_validated",
        user_id=payment["user_id"],
        quota_id=payment["quota_id"],
        details={
            "payment_id": payment_id,
            "status": validation.validation_status,
            "admin_id": current_user["id"],
            "notes": validation.admin_notes
        }
    )
    
    return {"success": True, "message": message}

@router.get("/pending")
async def get_pending_payments(current_user: dict = Depends(get_current_admin)):
    """Lista pagamentos pendentes (apenas admin)"""
    db = await get_db()
    
    payments = await db.payments.find(
        {"validation_status": "pending"},
        {"_id": 0}
    ).sort("created_at", 1).to_list(None)
    
    # Busca dados dos usuários
    user_ids = [p["user_id"] for p in payments]
    users = await db.users.find(
        {"id": {"$in": user_ids}},
        {"_id": 0, "id": 1, "nickname": 1, "email": 1}
    ).to_list(None)
    user_map = {u["id"]: u for u in users}
    
    # Adiciona info do usuário
    for payment in payments:
        user = user_map.get(payment["user_id"], {})
        payment["user_nickname"] = user.get("nickname", "Desconhecido")
        payment["user_email"] = user.get("email", "")
    
    return payments