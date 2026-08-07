from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    func
)

from backend.database import Base


class Treino(Base):
    __tablename__ = "treinos"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    aluno_id = Column(
        Integer,
        ForeignKey("alunos.id"),
        nullable=False,
        index=True
    )

    personal_id = Column(
        Integer,
        ForeignKey("personais.id"),
        nullable=False,
        index=True
    )

    nome = Column(
        String,
        nullable=False
    )

    objetivo = Column(String)

    descricao = Column(Text)

    sugestao_original = Column(Text)

    observacoes_professor = Column(Text)

    status = Column(
        String,
        nullable=False,
        default="sugestao"
    )

    versao = Column(
        Integer,
        nullable=False,
        default=1
    )

    treino_anterior_id = Column(
        Integer,
        ForeignKey("treinos.id"),
        nullable=True
    )

    criado_em = Column(
        DateTime,
        nullable=False,
        server_default=func.now()
    )

    atualizado_em = Column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )

    aprovado_em = Column(
        DateTime,
        nullable=True
    )

    enviado_em = Column(
        DateTime,
        nullable=True
    )