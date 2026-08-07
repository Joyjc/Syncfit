from typing import Optional
from pydantic import BaseModel, ConfigDict


class AlunoCreate(BaseModel):
    nome: str
    cpf: str
    nascimento: Optional[str] = None
    telefone: Optional[str] = None
    email: Optional[str] = None
    endereco: Optional[str] = None
    objetivo: Optional[str] = None
    matricula: Optional[str] = None
    altura: Optional[float] = None
    peso: Optional[float] = None
    personal_id: int


class AlunoResponse(AlunoCreate):
    id: int
    imc: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)