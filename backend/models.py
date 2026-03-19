from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class Odds(BaseModel):
    casa: float
    empate: float
    visitante: float

class Jogo(BaseModel):
    id: int
    casa: str
    visitante: str
    odds: Odds
    campeonato: str
    tempo: str
    placar_casa: Optional[int] = 0
    placar_visitante: Optional[int] = 0
    data_jogo: str
    hora_jogo: str
    ao_vivo: bool = False

class JogosResponse(BaseModel):
    jogos: List[Jogo]
    total: int
    timestamp: datetime
    fonte: str