from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import SessionLocal
from backend import models
from backend.schemas.exercicio import (
    ExercicioCreate,
    ExercicioUpdate,
    ExercicioResponse
)


router = APIRouter(
    prefix="/exercicios",
    tags=["Exercícios"]
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def buscar_exercicio_ou_erro(
    exercicio_id: int,
    db: Session
):
    exercicio = db.query(models.Exercicio).filter(
        models.Exercicio.id == exercicio_id
    ).first()

    if not exercicio:
        raise HTTPException(
            status_code=404,
            detail="Exercício não encontrado"
        )

    return exercicio


@router.post(
    "/",
    response_model=ExercicioResponse,
    status_code=201
)
def criar_exercicio(
    dados: ExercicioCreate,
    db: Session = Depends(get_db)
):
    treino = db.query(models.Treino).filter(
        models.Treino.id == dados.treino_id
    ).first()

    if not treino:
        raise HTTPException(
            status_code=404,
            detail="Treino não encontrado"
        )

    exercicio = models.Exercicio(
        **dados.model_dump()
    )

    db.add(exercicio)

    if treino.status in ["sugestao", "aprovado", "enviado"]:
        treino.status = "em_edicao"

    db.commit()
    db.refresh(exercicio)

    return exercicio


@router.get(
    "/",
    response_model=list[ExercicioResponse]
)
def listar_exercicios(
    db: Session = Depends(get_db)
):
    return db.query(
        models.Exercicio
    ).order_by(
        models.Exercicio.treino_id,
        models.Exercicio.ordem
    ).all()


@router.get(
    "/treino/{treino_id}",
    response_model=list[ExercicioResponse]
)
def listar_exercicios_do_treino(
    treino_id: int,
    db: Session = Depends(get_db)
):
    treino = db.query(models.Treino).filter(
        models.Treino.id == treino_id
    ).first()

    if not treino:
        raise HTTPException(
            status_code=404,
            detail="Treino não encontrado"
        )

    return db.query(models.Exercicio).filter(
        models.Exercicio.treino_id == treino_id
    ).order_by(
        models.Exercicio.ordem
    ).all()


@router.get(
    "/{exercicio_id}",
    response_model=ExercicioResponse
)
def buscar_exercicio(
    exercicio_id: int,
    db: Session = Depends(get_db)
):
    return buscar_exercicio_ou_erro(
        exercicio_id,
        db
    )


@router.put(
    "/{exercicio_id}",
    response_model=ExercicioResponse
)
def editar_exercicio(
    exercicio_id: int,
    dados: ExercicioUpdate,
    db: Session = Depends(get_db)
):
    exercicio = buscar_exercicio_ou_erro(
        exercicio_id,
        db
    )

    alteracoes = dados.model_dump(
        exclude_unset=True
    )

    for campo, valor in alteracoes.items():
        setattr(exercicio, campo, valor)

    treino = db.query(models.Treino).filter(
        models.Treino.id == exercicio.treino_id
    ).first()

    if treino:
        treino.status = "em_edicao"

    db.commit()
    db.refresh(exercicio)

    return exercicio


@router.delete(
    "/{exercicio_id}"
)
def excluir_exercicio(
    exercicio_id: int,
    db: Session = Depends(get_db)
):
    exercicio = buscar_exercicio_ou_erro(
        exercicio_id,
        db
    )

    treino_id = exercicio.treino_id

    db.delete(exercicio)

    treino = db.query(models.Treino).filter(
        models.Treino.id == treino_id
    ).first()

    if treino:
        treino.status = "em_edicao"

    db.commit()

    return {
        "mensagem": "Exercício excluído com sucesso"
    }