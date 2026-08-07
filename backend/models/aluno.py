from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Text,
    ForeignKey
)
    
from backend.database import Base


class Aluno(Base):
    __tablename__ = "alunos"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    nome = Column(
        String,
        nullable=False
    )

    cpf = Column(
        String,
        nullable=False
    )

    nascimento = Column(String)
    telefone = Column(String)
    email = Column(String)
    endereco = Column(String)
    objetivo = Column(String)
    matricula = Column(String)

    doencas = Column(String)
    lesoes = Column(String)
    cirurgias = Column(String)
    dores = Column(String)
    alergias = Column(String)
    medicamentos = Column(String)

    qualidade_sono = Column(String)
    horas_sono = Column(Float)
    nivel_estresse = Column(String)
    consumo_agua = Column(Float)
    alimentacao = Column(String)
    consumo_alcool = Column(String)
    tabagismo = Column(String)

    nivel_atividade_fisica = Column(String)
    historico_treinamento = Column(String)
    dias_treino = Column(String)
    horario_treino = Column(String)
    duracao_treino = Column(Integer)
    observacoes_horario = Column(Text)


    altura = Column(Float)
    peso = Column(Float)
    imc = Column(Float)

    personal_id = Column(
        Integer,
        ForeignKey("personais.id"),
        nullable=False,
        index=True
    )