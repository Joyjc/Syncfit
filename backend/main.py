from calendar import monthrange
from datetime import date
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from backend.database import Base, engine, get_db
from backend import models, schemas
from backend.models import Personal, Aluno, Treino, LancamentoFinanceiro
from backend.security import get_current_personal
from backend.routers import auth, personais

Base.metadata.create_all(bind=engine)
app = FastAPI(title="SyncFit API", version="1.1.0", description="Gestão de alunos, treinos e financeiro para personal trainers.")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(auth.router)
app.include_router(personais.router)

@app.get("/")
def root():
    return {"message": "SyncFit API", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/alunos", response_model=list[schemas.AlunoResponse], tags=["Alunos"])
def listar_alunos(db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    return db.query(Aluno).filter(Aluno.personal_id == personal.id).order_by(Aluno.nome).all()

@app.post("/alunos", response_model=schemas.AlunoResponse, status_code=201, tags=["Alunos"])
def criar_aluno(dados: schemas.AlunoCreate, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    aluno = Aluno(**dados.model_dump(), personal_id=personal.id)
    db.add(aluno)
    db.commit()
    db.refresh(aluno)
    return aluno

@app.put("/alunos/{aluno_id}", response_model=schemas.AlunoResponse, tags=["Alunos"])
def atualizar_aluno(aluno_id: int, dados: schemas.AlunoCreate, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    aluno = db.query(Aluno).filter(Aluno.id == aluno_id, Aluno.personal_id == personal.id).first()
    if not aluno:
        raise HTTPException(404, "Aluno não encontrado")
    for key, value in dados.model_dump().items():
        setattr(aluno, key, value)
    db.commit()
    db.refresh(aluno)
    return aluno

@app.delete("/alunos/{aluno_id}", status_code=204, tags=["Alunos"])
def excluir_aluno(aluno_id: int, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    aluno = db.query(Aluno).filter(Aluno.id == aluno_id, Aluno.personal_id == personal.id).first()
    if not aluno:
        raise HTTPException(404, "Aluno não encontrado")
    db.delete(aluno)
    db.commit()

@app.get("/treinos", response_model=list[schemas.TreinoResponse], tags=["Treinos"])
def listar_treinos(aluno_id: int | None = None, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    query = db.query(Treino).join(Aluno).filter(Aluno.personal_id == personal.id)
    if aluno_id is not None:
        query = query.filter(Treino.aluno_id == aluno_id)
    return query.order_by(Treino.criado_em.desc()).all()

@app.post("/treinos", response_model=schemas.TreinoResponse, status_code=201, tags=["Treinos"])
def criar_treino(dados: schemas.TreinoCreate, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    aluno = db.query(Aluno).filter(Aluno.id == dados.aluno_id, Aluno.personal_id == personal.id).first()
    if not aluno:
        raise HTTPException(404, "Aluno não encontrado")
    treino = Treino(**dados.model_dump())
    db.add(treino)
    db.commit()
    db.refresh(treino)
    return treino

@app.put("/treinos/{treino_id}", response_model=schemas.TreinoResponse, tags=["Treinos"])
def atualizar_treino(treino_id: int, dados: schemas.TreinoCreate, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    treino = db.query(Treino).join(Aluno).filter(Treino.id == treino_id, Aluno.personal_id == personal.id).first()
    aluno = db.query(Aluno).filter(Aluno.id == dados.aluno_id, Aluno.personal_id == personal.id).first()
    if not treino or not aluno:
        raise HTTPException(404, "Treino ou aluno não encontrado")
    for key, value in dados.model_dump().items():
        setattr(treino, key, value)
    db.commit()
    db.refresh(treino)
    return treino

@app.delete("/treinos/{treino_id}", status_code=204, tags=["Treinos"])
def excluir_treino(treino_id: int, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    treino = db.query(Treino).join(Aluno).filter(Treino.id == treino_id, Aluno.personal_id == personal.id).first()
    if not treino:
        raise HTTPException(404, "Treino não encontrado")
    db.delete(treino)
    db.commit()

@app.get("/financeiro", response_model=list[schemas.LancamentoResponse], tags=["Financeiro"])
def listar_lancamentos(mes: int | None = Query(default=None, ge=1, le=12), ano: int | None = Query(default=None, ge=2000, le=2100), status: str | None = None, tipo: str | None = None, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    query = db.query(LancamentoFinanceiro).filter(LancamentoFinanceiro.personal_id == personal.id)
    if mes is not None:
        query = query.filter(LancamentoFinanceiro.vencimento != None)
        query = query.filter(__import__("sqlalchemy").extract("month", LancamentoFinanceiro.vencimento) == mes)
    if ano is not None:
        query = query.filter(__import__("sqlalchemy").extract("year", LancamentoFinanceiro.vencimento) == ano)
    if status:
        query = query.filter(LancamentoFinanceiro.status == status)
    if tipo:
        query = query.filter(LancamentoFinanceiro.tipo == tipo)
    return query.order_by(LancamentoFinanceiro.vencimento.desc(), LancamentoFinanceiro.id.desc()).all()

@app.post("/financeiro", response_model=schemas.LancamentoResponse, status_code=201, tags=["Financeiro"])
def criar_lancamento(dados: schemas.LancamentoCreate, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    if dados.aluno_id is not None and not db.query(Aluno).filter(Aluno.id == dados.aluno_id, Aluno.personal_id == personal.id).first():
        raise HTTPException(404, "Aluno não encontrado")
    lancamento = LancamentoFinanceiro(**dados.model_dump(), personal_id=personal.id)
    db.add(lancamento)
    db.commit()
    db.refresh(lancamento)
    return lancamento

@app.put("/financeiro/{lancamento_id}", response_model=schemas.LancamentoResponse, tags=["Financeiro"])
def atualizar_lancamento(lancamento_id: int, dados: schemas.LancamentoUpdate, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    lancamento = db.query(LancamentoFinanceiro).filter(LancamentoFinanceiro.id == lancamento_id, LancamentoFinanceiro.personal_id == personal.id).first()
    if not lancamento:
        raise HTTPException(404, "Lançamento não encontrado")
    if dados.aluno_id is not None and not db.query(Aluno).filter(Aluno.id == dados.aluno_id, Aluno.personal_id == personal.id).first():
        raise HTTPException(404, "Aluno não encontrado")
    for key, value in dados.model_dump().items():
        setattr(lancamento, key, value)
    db.commit()
    db.refresh(lancamento)
    return lancamento

@app.patch("/financeiro/{lancamento_id}/status", response_model=schemas.LancamentoResponse, tags=["Financeiro"])
def atualizar_status_financeiro(lancamento_id: int, status: str, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    if status not in ("pendente", "pago", "cancelado"):
        raise HTTPException(422, "Status inválido")
    lancamento = db.query(LancamentoFinanceiro).filter(LancamentoFinanceiro.id == lancamento_id, LancamentoFinanceiro.personal_id == personal.id).first()
    if not lancamento:
        raise HTTPException(404, "Lançamento não encontrado")
    lancamento.status = status
    db.commit()
    db.refresh(lancamento)
    return lancamento

@app.delete("/financeiro/{lancamento_id}", status_code=204, tags=["Financeiro"])
def excluir_lancamento(lancamento_id: int, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    lancamento = db.query(LancamentoFinanceiro).filter(LancamentoFinanceiro.id == lancamento_id, LancamentoFinanceiro.personal_id == personal.id).first()
    if not lancamento:
        raise HTTPException(404, "Lançamento não encontrado")
    db.delete(lancamento)
    db.commit()

@app.post("/mensalidades", response_model=list[schemas.LancamentoResponse], status_code=201, tags=["Financeiro"])
def gerar_mensalidades(dados: schemas.MensalidadeCreate, db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    aluno = db.query(Aluno).filter(Aluno.id == dados.aluno_id, Aluno.personal_id == personal.id).first()
    if not aluno:
        raise HTTPException(404, "Aluno não encontrado")
    hoje = date.today()
    criados = []
    for offset in range(dados.meses):
        indice = hoje.month - 1 + offset
        ano = hoje.year + indice // 12
        mes = indice % 12 + 1
        vencimento = date(ano, mes, min(dados.dia_vencimento, monthrange(ano, mes)[1]))
        item = LancamentoFinanceiro(personal_id=personal.id, aluno_id=aluno.id, descricao=f"{dados.descricao} - {mes:02d}/{ano}", tipo="receita", valor=dados.valor, vencimento=vencimento, status="pendente")
        db.add(item)
        criados.append(item)
    db.commit()
    for item in criados:
        db.refresh(item)
    return criados

@app.get("/relatorios/resumo", tags=["Relatórios"])
def relatorio_resumo(db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    hoje = date.today()
    lancamentos = db.query(LancamentoFinanceiro).filter(LancamentoFinanceiro.personal_id == personal.id).all()
    mes = [x for x in lancamentos if x.vencimento and x.vencimento.month == hoje.month and x.vencimento.year == hoje.year]
    return {
        "alunos": db.query(Aluno).filter(Aluno.personal_id == personal.id).count(),
        "treinos": db.query(Treino).join(Aluno).filter(Aluno.personal_id == personal.id).count(),
        "receitas_pagas": round(sum(x.valor for x in mes if x.tipo == "receita" and x.status == "pago"), 2),
        "despesas_pagas": round(sum(x.valor for x in mes if x.tipo == "despesa" and x.status == "pago"), 2),
        "a_receber": round(sum(x.valor for x in mes if x.tipo == "receita" and x.status == "pendente"), 2),
        "a_pagar": round(sum(x.valor for x in mes if x.tipo == "despesa" and x.status == "pendente"), 2),
        "saldo_mes": round(sum(x.valor if x.tipo == "receita" else -x.valor for x in mes if x.status == "pago"), 2),
        "mes": hoje.month,
        "ano": hoje.year,
    }

@app.get("/relatorios/financeiro", tags=["Relatórios"])
def relatorio_financeiro(mes: int = Query(ge=1, le=12), ano: int = Query(ge=2000, le=2100), db: Session = Depends(get_db), personal: Personal = Depends(get_current_personal)):
    items = db.query(LancamentoFinanceiro).filter(LancamentoFinanceiro.personal_id == personal.id).all()
    items = [x for x in items if x.vencimento and x.vencimento.month == mes and x.vencimento.year == ano]
    return {
        "mes": mes, "ano": ano,
        "receitas": round(sum(x.valor for x in items if x.tipo == "receita"), 2),
        "despesas": round(sum(x.valor for x in items if x.tipo == "despesa"), 2),
        "receitas_pagas": round(sum(x.valor for x in items if x.tipo == "receita" and x.status == "pago"), 2),
        "despesas_pagas": round(sum(x.valor for x in items if x.tipo == "despesa" and x.status == "pago"), 2),
        "pendente": round(sum(x.valor for x in items if x.status == "pendente"), 2),
        "saldo_pago": round(sum(x.valor if x.tipo == "receita" else -x.valor for x in items if x.status == "pago"), 2),
        "lancamentos": [{"id": x.id, "descricao": x.descricao, "tipo": x.tipo, "valor": x.valor, "status": x.status, "vencimento": x.vencimento.isoformat() if x.vencimento else None} for x in items],
    }
