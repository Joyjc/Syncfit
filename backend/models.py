from sqlalchemy import Column, Integer, String, Float, Date
from database import Base


class Aluno(Base):
    __tablename__ = "alunos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    data_nascimento = Column(Date)
    telefone = Column(String(20))
    email = Column(String(100))
    peso = Column(Float)
    altura = Column(Float)