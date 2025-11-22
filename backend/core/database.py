from motor.motor_asyncio import AsyncIOMotorClient
import os

# Cliente MongoDB (será inicializado no startup)
client: AsyncIOMotorClient = None
db = None

async def connect_to_mongo():
    """Conecta ao MongoDB"""
    global client, db
    mongo_url = os.environ.get('MONGO_URL')
    db_name = os.environ.get('DB_NAME', 'bolaoclub')
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    print(f"✅ Conectado ao MongoDB: {db_name}")

async def close_mongo_connection():
    """Fecha conexão com MongoDB"""
    global client
    if client:
        client.close()
        print("❌ Conexão com MongoDB fechada")

async def get_db():
    """Retorna instância do banco de dados"""
    return db