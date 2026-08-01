from sqlalchemy import Column, Integer, String
from backend.database import Base


class Personal(Base):
    __tablename__ = "personais"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    senha = Column(String, nullable=False)
    telefone = Column(String)
    cref = Column(String, unique=True)

