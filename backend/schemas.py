from pydantic_import BaseModel

from pydantic import BaseModel


class PersonalCreate(BaseModel):
    nome: str
    email: str
    senha: str
    telefone: str | None = None
    cref: str | None = None


class PersonalResponse(BaseModel):
    id: int
    nome: str
    email: str
    telefone: str | None = None
    cref: str | None = None

    class Config:
        from_attributes = True