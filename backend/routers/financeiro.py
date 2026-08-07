from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.aluno import Aluno
from backend.models.mensalidade import Mensalidade
from backend.schemas.mensalidade import (
    MensalidadeCreate,
    MensalidadeResponse,
    MensalidadeUpdate,
)


router = APIRouter(
    prefix="/financeiro",
    tags=["Financeiro"],
)


def atualizar_mensalidades_atrasadas(db: Session):
    mensalidades = db.query(Mensalidade).filter(
        Mensalidade.status == "pendente",
        Mensalidade.vencimento < date.today(),
    ).all()

    if mensalidades:
        for mensalidade in mensalidades:
            mensalidade.status = "atrasado"

        db.commit()


@router.post(
    "/mensalidades",
    response_model=MensalidadeResponse,
    status_code=201,
)
def criar_mensalidade(
    dados: MensalidadeCreate,
    db: Session = Depends(get_db),
):
    aluno = db.query(Aluno).filter(
        Aluno.id == dados.aluno_id,
        Aluno.personal_id == dados.personal_id,
    ).first()

    if not aluno:
        raise HTTPException(
            status_code=404,
            detail="Aluno não encontrado para este personal",
        )

    mensalidade = Mensalidade(**dados.model_dump())

    try:
        db.add(mensalidade)
        db.commit()
        db.refresh(mensalidade)
        return mensalidade

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Este aluno já possui mensalidade neste mês",
        )


@router.get(
    "/mensalidades",
    response_model=list[MensalidadeResponse],
)
def listar_mensalidades(
    personal_id: int,
    status: Optional[str] = Query(default=None),
    aluno_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
):
    atualizar_mensalidades_atrasadas(db)

    consulta = db.query(Mensalidade).filter(
        Mensalidade.personal_id == personal_id
    )

    if status:
        consulta = consulta.filter(
            Mensalidade.status == status.lower()
        )

    if aluno_id:
        consulta = consulta.filter(
            Mensalidade.aluno_id == aluno_id
        )

    return consulta.order_by(
        Mensalidade.vencimento.desc()
    ).all()


@router.get(
    "/alunos/{aluno_id}/mensalidades",
    response_model=list[MensalidadeResponse],
)
def listar_mensalidades_do_aluno(
    aluno_id: int,
    personal_id: int,
    db: Session = Depends(get_db),
):
    atualizar_mensalidades_atrasadas(db)

    aluno = db.query(Aluno).filter(
        Aluno.id == aluno_id,
        Aluno.personal_id == personal_id,
    ).first()

    if not aluno:
        raise HTTPException(
            status_code=404,
            detail="Aluno não encontrado para este personal",
        )

    return db.query(Mensalidade).filter(
        Mensalidade.aluno_id == aluno_id,
        Mensalidade.personal_id == personal_id,
    ).order_by(
        Mensalidade.vencimento.desc()
    ).all()


@router.put(
    "/mensalidades/{mensalidade_id}",
    response_model=MensalidadeResponse,
)
def editar_mensalidade(
    mensalidade_id: int,
    dados: MensalidadeUpdate,
    db: Session = Depends(get_db),
):
    mensalidade = db.query(Mensalidade).filter(
        Mensalidade.id == mensalidade_id
    ).first()

    if not mensalidade:
        raise HTTPException(
            status_code=404,
            detail="Mensalidade não encontrada",
        )

    alteracoes = dados.model_dump(exclude_unset=True)

    for campo, valor in alteracoes.items():
        setattr(mensalidade, campo, valor)

    try:
        db.commit()
        db.refresh(mensalidade)
        return mensalidade

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Já existe uma mensalidade para este mês",
        )


@router.post(
    "/mensalidades/{mensalidade_id}/pagar",
    response_model=MensalidadeResponse,
)
def registrar_pagamento(
    mensalidade_id: int,
    forma_pagamento: str,
    db: Session = Depends(get_db),
):
    formas_permitidas = {
        "pix",
        "dinheiro",
        "cartao",
        "transferencia",
        "boleto",
    }

    forma_pagamento = forma_pagamento.lower()

    if forma_pagamento not in formas_permitidas:
        raise HTTPException(
            status_code=400,
            detail="Forma de pagamento inválida",
        )

    mensalidade = db.query(Mensalidade).filter(
        Mensalidade.id == mensalidade_id
    ).first()

    if not mensalidade:
        raise HTTPException(
            status_code=404,
            detail="Mensalidade não encontrada",
        )

    mensalidade.status = "pago"
    mensalidade.forma_pagamento = forma_pagamento
    mensalidade.data_pagamento = date.today()

    db.commit()
    db.refresh(mensalidade)

    return mensalidade


@router.delete(
    "/mensalidades/{mensalidade_id}",
    status_code=204,
)
def excluir_mensalidade(
    mensalidade_id: int,
    db: Session = Depends(get_db),
):
    mensalidade = db.query(Mensalidade).filter(
        Mensalidade.id == mensalidade_id
    ).first()

    if not mensalidade:
        raise HTTPException(
            status_code=404,
            detail="Mensalidade não encontrada",
        )

    db.delete(mensalidade)
    db.commit()