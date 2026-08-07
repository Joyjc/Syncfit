from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey
)

from backend.database import Base


class Exercicio(Base):
    __tablename__ = "exercicios"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    treino_id = Column(
        Integer,
        ForeignKey("treinos.id"),
        nullable=False,
        index=True
    )

    ordem = Column(
        Integer,
        nullable=False,
        default=1
    )

    nome = Column(
        String,
        nullable=False
    )

    grupo_muscular = Column(String)

    series = Column(Integer)

    repeticoes = Column(String)

    carga = Column(String)

    descanso = Column(String)

    duracao = Column(String)

    observacoes = Column(Text)