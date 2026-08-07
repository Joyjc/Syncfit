from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database import SessionLocal
from backend import models
from backend.schemas.treino import (
    TreinoCreate,
    TreinoUpdate,
    TreinoResponse
)


router = APIRouter(
    prefix="/treinos",
    tags=["Treinos"]
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def buscar_treino_ou_erro(
    treino_id: int,
    db: Session
):
    treino = db.query(models.Treino).filter(
        models.Treino.id == treino_id
    ).first()

    if not treino:
        raise HTTPException(
            status_code=404,
            detail="Treino não encontrado"
        )

    return treino


@router.post(
    "/",
    response_model=TreinoResponse,
    status_code=201
)
def criar_treino(
    dados: TreinoCreate,
    db: Session = Depends(get_db)
):
    aluno = db.query(models.Aluno).filter(
        models.Aluno.id == dados.aluno_id
    ).first()

    if not aluno:
        raise HTTPException(
            status_code=404,
            detail="Aluno não encontrado"
        )

    treino = models.Treino(
        **dados.model_dump()
    )

    db.add(treino)
    db.commit()
    db.refresh(treino)

    return treino


@router.get(
    "/",
    response_model=list[TreinoResponse]
)
def listar_treinos(
    aluno_id: Optional[int] = Query(default=None),
    personal_id: Optional[int] = Query(default=None),
    status: Optional[str] = Query(default=None),
    db: Session = Depends(get_db)
):
    consulta = db.query(models.Treino)

    if aluno_id is not None:
        consulta = consulta.filter(
            models.Treino.aluno_id == aluno_id
        )

    if personal_id is not None:
        consulta = consulta.filter(
            models.Treino.personal_id == personal_id
        )

    if status:
        consulta = consulta.filter(
            models.Treino.status == status
        )

    return consulta.order_by(
        models.Treino.criado_em.desc()
    ).all()


@router.get(
    "/{treino_id}",
    response_model=TreinoResponse
)
def buscar_treino(
    treino_id: int,
    db: Session = Depends(get_db)
):
    return buscar_treino_ou_erro(
        treino_id,
        db
    )


@router.put(
    "/{treino_id}",
    response_model=TreinoResponse
)
def editar_treino(
    treino_id: int,
    dados: TreinoUpdate,
    db: Session = Depends(get_db)
):
    treino = buscar_treino_ou_erro(
        treino_id,
        db
    )

    alteracoes = dados.model_dump(
        exclude_unset=True
    )

    for campo, valor in alteracoes.items():
        setattr(treino, campo, valor)

    if "status" not in alteracoes:
        treino.status = "em_edicao"

    treino.atualizado_em = datetime.now()

    db.commit()
    db.refresh(treino)

    return treino


@router.post(
    "/{treino_id}/aprovar",
    response_model=TreinoResponse
)
def aprovar_treino(
    treino_id: int,
    db: Session = Depends(get_db)
):
    treino = buscar_treino_ou_erro(
        treino_id,
        db
    )

    treino.status = "aprovado"
    treino.aprovado_em = datetime.now()
    treino.atualizado_em = datetime.now()

    db.commit()
    db.refresh(treino)

    return treino


@router.post(
    "/{treino_id}/enviar",
    response_model=TreinoResponse
)
def enviar_treino(
    treino_id: int,
    db: Session = Depends(get_db)
):
    treino = buscar_treino_ou_erro(
        treino_id,
        db
    )

    if treino.status != "aprovado":
        raise HTTPException(
            status_code=400,
            detail=(
                "O treino precisa ser aprovado "
                "antes de ser enviado ao aluno"
            )
        )

    treino.status = "enviado"
    treino.enviado_em = datetime.now()
    treino.atualizado_em = datetime.now()

    db.commit()
    db.refresh(treino)

    return treino


@router.post(
    "/{treino_id}/nova-versao",
    response_model=TreinoResponse,
    status_code=201
)
def criar_nova_versao(
    treino_id: int,
    db: Session = Depends(get_db)
):
    treino_anterior = buscar_treino_ou_erro(
        treino_id,
        db
    )

    nova_versao = models.Treino(
        aluno_id=treino_anterior.aluno_id,
        personal_id=treino_anterior.personal_id,
        nome=treino_anterior.nome,
        objetivo=treino_anterior.objetivo,
        descricao=treino_anterior.descricao,
        sugestao_original=treino_anterior.sugestao_original,
        observacoes_professor=(
            treino_anterior.observacoes_professor
        ),
        status="em_edicao",
        versao=treino_anterior.versao + 1,
        treino_anterior_id=treino_anterior.id
    )

    db.add(nova_versao)
    db.flush()

    exercicios_anteriores = db.query(
        models.Exercicio
    ).filter(
        models.Exercicio.treino_id == treino_anterior.id
    ).all()

    for exercicio in exercicios_anteriores:
        novo_exercicio = models.Exercicio(
            treino_id=nova_versao.id,
            ordem=exercicio.ordem,
            nome=exercicio.nome,
            grupo_muscular=exercicio.grupo_muscular,
            series=exercicio.series,
            repeticoes=exercicio.repeticoes,
            carga=exercicio.carga,
            descanso=exercicio.descanso,
            duracao=exercicio.duracao,
            observacoes=exercicio.observacoes
        )

        db.add(novo_exercicio)

    db.commit()
    db.refresh(nova_versao)

    return nova_versao