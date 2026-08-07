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
    doencas: Optional[str] = None
    lesoes: Optional[str] = None
    cirurgias: Optional[str] = None
    dores: Optional[str] = None
    alergias: Optional[str] = None
    medicamentos: Optional[str] = None
    qualidade_sono: Optional[str] = None
    horas_sono: Optional[float] = None
    nivel_estresse: Optional[str] = None
    consumo_agua: Optional[float] = None
    alimentacao: Optional[str] = None
    consumo_alcool: Optional[str] = None
    tabagismo: Optional[str] = None

    nivel_atividade_fisica: Optional[str] = None
    historico_treinamento: Optional[str] = None
    dias_treino: Optional[str] = None
    horario_treino: Optional[str] = None
    duracao_treino: Optional[int] = None
    observacoes_horario: Optional[str] = None


class AlunoResponse(AlunoCreate):
    id: int
    imc: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)