"""
Script para criar usuário administrador inicial
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from core.auth import get_password_hash
from models.user import User
import os
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

async def create_admin():
    """Cria usuário admin se não existir"""
    mongo_url = os.environ.get('MONGO_URL')
    db_name = os.environ.get('DB_NAME', 'bolaoclub')
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Verifica se já existe admin
    existing_admin = await db.users.find_one({"role": "admin"})
    
    if existing_admin:
        print("✅ Usuário admin já existe!")
        print(f"   Email: {existing_admin['email']}")
        print(f"   Nickname: {existing_admin['nickname']}")
        client.close()
        return
    
    # Cria admin
    admin = User(
        email="admin@bolaoclub.com",
        full_name="Administrador",
        nickname="Admin",
        phone="(00) 00000-0000",
        is_adult=True,
        password_hash=get_password_hash("admin123"),
        role="admin"
    )
    
    await db.users.insert_one(admin.model_dump())
    
    print("🎉 Usuário admin criado com sucesso!")
    print(f"   Email: admin@bolaoclub.com")
    print(f"   Senha: admin123")
    print(f"   Nickname: Admin")
    print("\n⚠️  IMPORTANTE: Altere a senha após o primeiro login!")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(create_admin())
