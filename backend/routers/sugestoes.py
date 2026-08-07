from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from backend.dados.catalogo_treinos import catalogo_treinos


router = APIRouter(
    prefix="/sugestoes",
    tags=["Sugestões de Treinos"]
)


@router.get("/objetivos")
def listar_objetivos():
    objetivos = sorted({
        treino["objetivo"]
        for treino in catalogo_treinos
    })

    return objetivos


@router.get("/treinos")
def listar_sugestoes(
    objetivo: Optional[str] = Query(default=None),
    nivel: Optional[str] = Query(default=None)
):
    resultados = catalogo_treinos

    if objetivo:
        resultados = [
            treino for treino in resultados
            if treino["objetivo"].lower() == objetivo.lower()
        ]

    if nivel:
        resultados = [
            treino for treino in resultados
            if treino["nivel"].lower() == nivel.lower()
        ]

    return resultados


@router.get("/treinos/{treino_id}")
def buscar_sugestao(treino_id: int):
    for treino in catalogo_treinos:
        if treino["id"] == treino_id:
            return treino

    raise HTTPException(
        status_code=404,
        detail="Sugestão de treino não encontrada"
    )