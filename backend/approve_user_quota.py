"""
Script para aprovar automaticamente a cota de um usuário
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from models.payment import Payment
from datetime import datetime
import os
from dotenv import load_dotenv
from pathlib import Path
import uuid

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

async def approve_quota():
    """Aprova cota e cria pagamento fictício"""
    mongo_url = os.environ.get('MONGO_URL')
    db_name = os.environ.get('DB_NAME', 'bolaoclub')
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Busca o usuário teste@teste.com
    user = await db.users.find_one({"email": "teste@teste.com"}, {"_id": 0})
    if not user:
        print("❌ Usuário não encontrado!")
        client.close()
        return
    
    print(f"✅ Usuário encontrado: {user['nickname']} ({user['email']})")
    
    # Busca cotas pendentes deste usuário
    quotas = await db.quotas.find(
        {"user_id": user["id"], "payment_status": "pending"},
        {"_id": 0}
    ).to_list(None)
    
    if not quotas:
        print("⚠️ Nenhuma cota pendente encontrada para este usuário.")
        client.close()
        return
    
    print(f"\n📋 Encontradas {len(quotas)} cota(s) pendente(s)")
    
    # Aprova todas as cotas
    for idx, quota in enumerate(quotas, 1):
        print(f"\n🔄 Processando Cota #{idx}...")
        print(f"   ID: {quota['id']}")
        
        # Cria pagamento fictício
        payment = Payment(
            quota_id=quota["id"],
            user_id=user["id"],
            amount=50.0,
            pix_proof_url="/uploads/pix_proofs/simulado.jpg",
            payer_name=user["full_name"],
            transaction_time=datetime.utcnow(),
            auth_code="SIMULADO123456",
            validation_status="approved",
            validated_at=datetime.utcnow(),
            validated_by="admin",
            admin_notes="Aprovação automática para teste"
        )
        
        await db.payments.insert_one(payment.model_dump())
        print(f"   ✅ Pagamento criado e aprovado")
        
        # Atualiza status da cota para "paid"
        await db.quotas.update_one(
            {"id": quota["id"]},
            {"$set": {"payment_status": "paid"}}
        )
        print(f"   ✅ Cota VALIDADA!")
    
    print(f"\n🎉 Processo concluído!")
    print(f"   Total de cotas aprovadas: {len(quotas)}")
    print(f"\n💡 Agora você pode:")
    print(f"   1. Recarregar a página")
    print(f"   2. Ir em 'Meu Palpite'")
    print(f"   3. Clicar na cota VALIDADA")
    print(f"   4. Escolher seus 20 números!")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(approve_quota())
