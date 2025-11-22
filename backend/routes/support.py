from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, EmailStr
from core.auth import get_current_user
from core.database import get_db
from datetime import datetime
import uuid

router = APIRouter(prefix="/support", tags=["Suporte"])

class SupportMessage(BaseModel):
    subject: str
    message: str
    contact_email: EmailStr

@router.post("/message")
async def send_support_message(
    support_data: SupportMessage,
    current_user: dict = Depends(get_current_user)
):
    """Envia mensagem de suporte"""
    db = await get_db()
    
    # Salva mensagem no banco
    message_doc = {
        "id": str(uuid.uuid4()),
        "user_id": current_user["id"],
        "user_nickname": current_user["nickname"],
        "user_email": current_user["email"],
        "subject": support_data.subject,
        "message": support_data.message,
        "contact_email": support_data.contact_email,
        "status": "pending",
        "created_at": datetime.utcnow()
    }
    
    await db.support_messages.insert_one(message_doc)
    
    # TODO: Aqui você poderia integrar com serviço de email (SendGrid, etc)
    # para enviar notificação ao suporte
    
    return {
        "success": True,
        "message": "Mensagem enviada com sucesso! Responderemos em até 24-48 horas.",
        "ticket_id": message_doc["id"]
    }

@router.get("/my-messages")
async def get_my_messages(current_user: dict = Depends(get_current_user)):
    """Lista minhas mensagens de suporte"""
    db = await get_db()
    
    messages = await db.support_messages.find(
        {"user_id": current_user["id"]},
        {"_id": 0}
    ).sort("created_at", -1).to_list(None)
    
    return {"messages": messages}