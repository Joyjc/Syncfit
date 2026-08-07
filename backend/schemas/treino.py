from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict


StatusTreino = Literal[
    "sugestao",
    "em_edicao",
    "aprovado",
    "enviado"
]


class TreinoCreate(BaseModel):
    aluno_id: int
    personal_id: int
    nome: str

    objetivo: Optional[str] = None
    descricao: Optional[str] = None
    sugestao_original: Optional[str] = None
    observacoes_professor: Optional[str] = None

    status: StatusTreino = "sugestao"

    versao: int = 1

    treino_anterior_id: Optional[int] = None


class TreinoUpdate(BaseModel):
    nome: Optional[str] = None
    objetivo: Optional[str] = None
    descricao: Optional[str] = None
    observacoes_professor: Optional[str] = None

    status: Optional[StatusTreino] = None


class TreinoResponse(TreinoCreate):
    id: int

    criado_em: datetime
    atualizado_em: datetime
    aprovado_em: Optional[datetime] = None
    enviado_em: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)