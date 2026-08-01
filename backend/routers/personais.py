from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import SessionLocal
from backend import schemas, crud


router = APIRouter(
    prefix="/personais",
    tags=["Personais"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/")
def criar_personal(
    personal: schemas.PersonalCreate,
    db: Session = Depends(get_db)
):
    return crud.criar_personal(db, personal)


@router.get("/")
def listar_personais(
    db: Session = Depends(get_db)
):
    return crud.listar_personais(db)