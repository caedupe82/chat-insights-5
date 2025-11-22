from fastapi import FastAPI, APIRouter
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path

# Carrega variáveis de ambiente
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Importa funções de banco de dados
from core.database import connect_to_mongo, close_mongo_connection

# Importa rotas
from routes import (
    auth_router,
    cycles_router,
    quotas_router,
    payments_router,
    draws_router,
    ranking_router,
    prizes_router,
    audit_router,
    support_router
)

# Cria a aplicação
app = FastAPI(
    title="BolãoClub API",
    description="API completa para sistema de bolão da Quina",
    version="1.0.0"
)

# Cria router com prefixo /api
api_router = APIRouter(prefix="/api")

# Rota de health check
@api_router.get("/")
async def root():
    return {
        "message": "BolãoClub API",
        "version": "1.0.0",
        "status": "online"
    }

@api_router.get("/health")
async def health_check():
    return {"status": "healthy"}

# Inclui todas as rotas no router
api_router.include_router(auth_router)
api_router.include_router(cycles_router)
api_router.include_router(quotas_router)
api_router.include_router(payments_router)
api_router.include_router(draws_router)
api_router.include_router(ranking_router)
api_router.include_router(prizes_router)
api_router.include_router(audit_router)
api_router.include_router(support_router)

# Inclui o router principal no app
app.include_router(api_router)

# Serve arquivos estáticos (comprovantes PIX)
uploads_dir = "/app/backend/uploads"
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")

# Configura CORS
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configura logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Eventos de inicialização e encerramento
@app.on_event("startup")
async def startup_event():
    """Executa ao iniciar a aplicação"""
    logger.info("⚡ Iniciando BolãoClub API...")
    await connect_to_mongo()
    logger.info("✅ BolãoClub API iniciada com sucesso!")

@app.on_event("shutdown")
async def shutdown_event():
    """Executa ao encerrar a aplicação"""
    logger.info("🛑 Encerrando BolãoClub API...")
    await close_mongo_connection()
    logger.info("❌ BolãoClub API encerrada.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
