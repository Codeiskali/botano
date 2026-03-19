from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta
from scraper import BetanoScraper
from models import JogosResponse, Jogo, Odds
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Betano Scraper API",
    description="API para scraping de odds da Betano",
    version="1.0.0"
)

# Configura CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cache simples
cache = {
    "jogos": None,
    "timestamp": None
}

@app.get("/")
async def root():
    return {
        "status": "online",
        "message": "🎯 API do Analisador de Apostas Betano",
        "endpoints": {
            "jogos_hoje": "/api/jogos/hoje",
            "jogos_mock": "/api/jogos/mock",
            "docs": "/docs"
        }
    }

@app.get("/api/jogos/hoje", response_model=JogosResponse)
async def get_jogos_hoje():
    """Retorna os jogos de hoje da Betano"""
    global cache
    
    # Verifica cache (válido por 5 minutos)
    if cache["jogos"] and cache["timestamp"]:
        idade_cache = (datetime.now() - cache["timestamp"]).seconds
        if idade_cache < 300:
            logger.info(f"📦 Retornando cache ({idade_cache}s)")
            return JogosResponse(
                jogos=cache["jogos"],
                total=len(cache["jogos"]),
                timestamp=datetime.now(),
                fonte="Betano (cache)"
            )
    
    # Faz scraping
    logger.info("🔄 Fazendo scraping da Betano...")
    scraper = BetanoScraper(headless=True)
    jogos = await scraper.scrape_jogos_hoje()
    
    # Atualiza cache
    cache["jogos"] = jogos
    cache["timestamp"] = datetime.now()
    
    return JogosResponse(
        jogos=jogos,
        total=len(jogos),
        timestamp=datetime.now(),
        fonte="Betano (tempo real)"
    )

@app.get("/api/jogos/mock")
async def get_jogos_mock():
    """Retorna dados mock para teste"""
    scraper = BetanoScraper()
    jogos = scraper._get_mock_jogos()
    
    return {
        "jogos": [j.dict() for j in jogos],
        "total": len(jogos),
        "timestamp": datetime.now().isoformat(),
        "fonte": "Mock (dados de exemplo)"
    }

@app.get("/api/health")
async def health_check():
    """Verifica se a API está funcionando"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "cache": {
            "tem_jogos": cache["jogos"] is not None,
            "ultima_atualizacao": cache["timestamp"].isoformat() if cache["timestamp"] else None
        }
    }