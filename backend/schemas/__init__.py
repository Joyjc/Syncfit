from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class PersonalCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    email: EmailStr
    senha: str = Field(min_length=8, max_length=128)
    telefone: str | None = None
    cref: str | None = None

class PersonalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    email: EmailStr
    telefone: str | None = None
    cref: str | None = None

class LoginSchema(BaseModel):
    email: EmailStr
    senha: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    personal: PersonalResponse

class AlunoCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    idade: int | None = Field(default=None, ge=1, le=120)
    telefone: str | None = Field(default=None, max_length=30)
    email: EmailStr | None = None
    peso: float | None = Field(default=None, gt=0, le=500)
    altura: float | None = Field(default=None, gt=0.3, le=2.8)
    objetivo: str | None = Field(default=None, max_length=180)

class AlunoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    idade: int | None
    telefone: str | None
    email: EmailStr | None
    peso: float | None
    altura: float | None
    objetivo: str | None

class TreinoCreate(BaseModel):
    aluno_id: int
    nome: str = Field(min_length=2, max_length=120)
    descricao: str | None = None
    duracao_minutos: int = Field(default=45, ge=5, le=300)

class TreinoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    aluno_id: int
    nome: str
    descricao: str | None
    duracao_minutos: int

class LancamentoCreate(BaseModel):
    aluno_id: int | None = None
    descricao: str = Field(min_length=2, max_length=180)
    tipo: str = Field(pattern="^(receita|despesa)$")
    valor: float = Field(gt=0)
    vencimento: date | None = None
    status: str = Field(default="pendente", pattern="^(pendente|pago|cancelado)$")

class LancamentoUpdate(BaseModel):
    aluno_id: int | None = None
    descricao: str = Field(min_length=2, max_length=180)
    tipo: str = Field(pattern="^(receita|despesa)$")
    valor: float = Field(gt=0)
    vencimento: date | None = None
    status: str = Field(pattern="^(pendente|pago|cancelado)$")

class LancamentoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    aluno_id: int | None
    descricao: str
    tipo: str
    valor: float
    vencimento: date | None
    status: str
    criado_em: datetime

class MensalidadeCreate(BaseModel):
    aluno_id: int
    valor: float = Field(gt=0)
    dia_vencimento: int = Field(ge=1, le=28)
    meses: int = Field(default=12, ge=1, le=24)
    descricao: str = Field(default="Mensalidade", max_length=160)
