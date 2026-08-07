from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import SessionLocal
from backend import schemas, crud


router = APIRouter(
    prefix="/alunos",
    tags=["Alunos"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", response_model=schemas.AlunoResponse)
def criar_aluno(
    aluno: schemas.AlunoCreate,
    db: Session = Depends(get_db)
):
    return crud.criar_aluno(db, aluno)


@router.get("/", response_model=list[schemas.AlunoResponse])
def listar_alunos(
    personal_id: int,
    db: Session = Depends(get_db)
):
    return crud.listar_alunos(db, personal_id)