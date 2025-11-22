"""
Script para criar usuário de teste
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

async def create_test_user():
    """Cria usuário de teste"""
    mongo_url = os.environ.get('MONGO_URL')
    db_name = os.environ.get('DB_NAME', 'bolaoclub')
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Verifica se já existe usuário de teste
    existing_user = await db.users.find_one({"email": "teste@bolaoclub.com"})
    
    if existing_user:
        print("✅ Usuário de teste já existe!")
        print(f"   Email: {existing_user['email']}")
        print(f"   Nickname: {existing_user['nickname']}")
        client.close()
        return
    
    # Cria usuário de teste
    user = User(
        email="teste@bolaoclub.com",
        full_name="Usuário de Teste",
        nickname="Testador",
        phone="(11) 99999-9999",
        is_adult=True,
        password_hash=get_password_hash("teste123"),
        role="user"
    )
    
    await db.users.insert_one(user.model_dump())
    
    print("🎉 Usuário de teste criado com sucesso!")
    print(f"   Email: teste@bolaoclub.com")
    print(f"   Senha: teste123")
    print(f"   Nickname: Testador")
    print(f"   Role: user")
    print("\n💡 Use estas credenciais para testar o sistema!")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(create_test_user())
