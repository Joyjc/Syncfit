from datetime import date, datetime
from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from backend.database import Base

class Personal(Base):
    __tablename__ = "personais"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    senha_hash = Column(String(255), nullable=False)
    telefone = Column(String(30))
    cref = Column(String(40), unique=True, nullable=True)
    alunos = relationship("Aluno", back_populates="personal", cascade="all, delete-orphan")
    lancamentos = relationship("LancamentoFinanceiro", back_populates="personal", cascade="all, delete-orphan")

class Aluno(Base):
    __tablename__ = "alunos"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(120), nullable=False)
    idade = Column(Integer, nullable=True)
    telefone = Column(String(30), nullable=True)
    email = Column(String(255), nullable=True)
    peso = Column(Float, nullable=True)
    altura = Column(Float, nullable=True)
    objetivo = Column(String(180), nullable=True)
    personal_id = Column(Integer, ForeignKey("personais.id"), nullable=False, index=True)
    criado_em = Column(DateTime, default=datetime.utcnow, nullable=False)
    personal = relationship("Personal", back_populates="alunos")
    treinos = relationship("Treino", back_populates="aluno", cascade="all, delete-orphan")
    lancamentos = relationship("LancamentoFinanceiro", back_populates="aluno", cascade="all, delete-orphan")

class Treino(Base):
    __tablename__ = "treinos"
    id = Column(Integer, primary_key=True, index=True)
    aluno_id = Column(Integer, ForeignKey("alunos.id"), nullable=False, index=True)
    nome = Column(String(120), nullable=False)
    descricao = Column(Text, nullable=True)
    duracao_minutos = Column(Integer, default=45)
    criado_em = Column(DateTime, default=datetime.utcnow, nullable=False)
    aluno = relationship("Aluno", back_populates="treinos")

class LancamentoFinanceiro(Base):
    __tablename__ = "lancamentos_financeiros"
    id = Column(Integer, primary_key=True, index=True)
    personal_id = Column(Integer, ForeignKey("personais.id"), nullable=False, index=True)
    aluno_id = Column(Integer, ForeignKey("alunos.id"), nullable=True, index=True)
    descricao = Column(String(180), nullable=False)
    tipo = Column(String(20), nullable=False)
    valor = Column(Float, nullable=False)
    vencimento = Column(Date, nullable=True)
    status = Column(String(20), default="pendente", nullable=False)
    criado_em = Column(DateTime, default=datetime.utcnow, nullable=False)
    aluno = relationship("Aluno", back_populates="lancamentos")
    personal = relationship("Personal", back_populates="lancamentos")
