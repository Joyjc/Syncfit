from typing import Optional

from pydantic import BaseModel, ConfigDict


class ExercicioCreate(BaseModel):
    treino_id: int
    ordem: int = 1
    nome: str

    grupo_muscular: Optional[str] = None
    series: Optional[int] = None
    repeticoes: Optional[str] = None
    carga: Optional[str] = None
    descanso: Optional[str] = None
    duracao: Optional[str] = None
    observacoes: Optional[str] = None


class ExercicioUpdate(BaseModel):
    ordem: Optional[int] = None
    nome: Optional[str] = None
    grupo_muscular: Optional[str] = None
    series: Optional[int] = None
    repeticoes: Optional[str] = None
    carga: Optional[str] = None
    descanso: Optional[str] = None
    duracao: Optional[str] = None
    observacoes: Optional[str] = None


class ExercicioResponse(ExercicioCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)