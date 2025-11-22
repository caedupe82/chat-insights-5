import httpx
from typing import Optional, Dict, Any
from datetime import datetime

QUINA_API_URL = "https://servicebus2.caixa.gov.br/portaldeloterias/api/quina"

async def fetch_quina_results(contest_number: Optional[int] = None) -> Dict[str, Any]:
    """Busca resultados da Quina da API da CAIXA
    
    Args:
        contest_number: Número do concurso (se None, busca o último)
    
    Returns:
        Dict com os dados do sorteio
    """
    try:
        url = QUINA_API_URL
        if contest_number:
            url = f"{url}/{contest_number}"
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
        
        # Extrai informações relevantes
        result = {
            "contest_number": data.get("numero"),
            "draw_date": data.get("dataApuracao"),
            "winning_numbers": sorted([int(num) for num in data.get("listaDezenas", [])]),
            "success": True
        }
        
        return result
    
    except httpx.HTTPError as e:
        return {
            "success": False,
            "error": f"Erro ao buscar resultados: {str(e)}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Erro inesperado: {str(e)}"
        }