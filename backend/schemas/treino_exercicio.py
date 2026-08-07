from typing import Optional

from pydantic import BaseModel, ConfigDict


class TreinoExercicioCreate(BaseModel):
    treino_id: int
    exercicio_id: int
    series: Optional[int] = None
    repeticoes: Optional[str] = None
    carga: Optional[float] = None
    descanso_segundos: Optional[int] = None
    ordem: Optional[int] = None
    observacoes: Optional[str] = None


class TreinoExercicioResponse(TreinoExercicioCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)