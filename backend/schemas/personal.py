from pydantic import BaseModel, EmailStr


class PersonalCreate(BaseModel):
    nome: str
    email: EmailStr
    senha: str
    telefone: str
    cref: str


class PersonalResponse(BaseModel):
    id: int
    nome: str
    email: EmailStr
    telefone: str
    cref: str

    class Config:
        from_attributes = True