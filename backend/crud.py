from sqlalchemy.orm import Session
from backend import models, schemas


def criar_personal(db: Session, personal: schemas.PersonalCreate):
    novo_personal = models.Personal(
        nome=personal.nome,
        email=personal.email,
        senha=personal.senha,
        telefone=personal.telefone,
        cref=personal.cref
    )

    db.add(novo_personal)
    db.commit()
    db.refresh(novo_personal)

    return novo_personal