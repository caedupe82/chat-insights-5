"""
Script para criar ciclo de exemplo para teste
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from models.cycle import Cycle
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

async def create_sample_cycle():
    """Cria um ciclo de exemplo"""
    mongo_url = os.environ.get('MONGO_URL')
    db_name = os.environ.get('DB_NAME', 'bolaoclub')
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Verifica se já existe ciclo ativo
    existing_cycle = await db.cycles.find_one({"status": "active"})
    
    if existing_cycle:
        print("✅ Já existe um ciclo ativo!")
        print(f"   Ciclo #{existing_cycle['cycle_number']}")
        print(f"   Mês: {existing_cycle['month_reference']}")
        client.close()
        return
    
    # Cria ciclo de exemplo
    now = datetime.utcnow()
    
    cycle = Cycle(
        cycle_number=1,
        month_reference="Novembro 2024",
        start_date=now,
        end_date=now + timedelta(days=30),
        picks_deadline=now + timedelta(days=5),
        alter_deadline=now + timedelta(days=7),
        first_draw_date=now + timedelta(days=8),
        quota_price=50.0,
        status="active",
        total_collected=0.0,
        mlp_value=0.0,
        total_participants=0,
        quotas_sold=0
    )
    
    await db.cycles.insert_one(cycle.model_dump())
    
    print("🎉 Ciclo de exemplo criado com sucesso!")
    print(f"   Ciclo #{cycle.cycle_number}")
    print(f"   Mês: {cycle.month_reference}")
    print(f"   Status: {cycle.status}")
    print(f"   Valor da Cota: R$ {cycle.quota_price:.2f}")
    print(f"   Data de Início: {cycle.start_date.strftime('%d/%m/%Y')}")
    print(f"   Data de Fim: {cycle.end_date.strftime('%d/%m/%Y')}")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(create_sample_cycle())
