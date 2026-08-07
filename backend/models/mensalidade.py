from sqlalchemy import (
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)

from backend.database import Base


class Mensalidade(Base):
    __tablename__ = "mensalidades"

    __table_args__ = (
        UniqueConstraint(
            "aluno_id",
            "mes_referencia",
            name="uq_mensalidade_aluno_mes",
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    aluno_id = Column(
        Integer,
        ForeignKey("alunos.id"),
        nullable=False,
        index=True,
    )

    personal_id = Column(
        Integer,
        ForeignKey("personais.id"),
        nullable=False,
        index=True,
    )

    mes_referencia = Column(
        String(7),
        nullable=False,
        index=True,
    )

    valor = Column(
        Numeric(10, 2),
        nullable=False,
    )

    vencimento = Column(
        Date,
        nullable=False,
        index=True,
    )

    status = Column(
        String(20),
        nullable=False,
        default="pendente",
        index=True,
    )

    forma_pagamento = Column(
        String(30),
        nullable=True,
    )

    data_pagamento = Column(
        Date,
        nullable=True,
    )

    comprovante = Column(
        Text,
        nullable=True,
    )

    observacoes = Column(
        Text,
        nullable=True,
    )

    criado_em = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    atualizado_em = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )