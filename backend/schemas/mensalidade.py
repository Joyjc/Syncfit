from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class StatusMensalidade(str, Enum):
    PENDENTE = "pendente"
    PAGO = "pago"
    ATRASADO = "atrasado"
    CANCELADO = "cancelado"


class FormaPagamento(str, Enum):
    PIX = "pix"
    DINHEIRO = "dinheiro"
    CARTAO = "cartao"
    TRANSFERENCIA = "transferencia"
    BOLETO = "boleto"


class MensalidadeBase(BaseModel):
    aluno_id: int
    personal_id: int

    mes_referencia: str = Field(
        min_length=7,
        max_length=7,
        examples=["2026-08"]
    )

    valor: Decimal = Field(gt=0, decimal_places=2)
    vencimento: date

    status: StatusMensalidade = StatusMensalidade.PENDENTE
    forma_pagamento: Optional[FormaPagamento] = None
    data_pagamento: Optional[date] = None
    comprovante: Optional[str] = None
    observacoes: Optional[str] = None


class MensalidadeCreate(MensalidadeBase):
    pass


class MensalidadeUpdate(BaseModel):
    mes_referencia: Optional[str] = Field(
        default=None,
        min_length=7,
        max_length=7
    )

    valor: Optional[Decimal] = Field(
        default=None,
        gt=0,
        decimal_places=2
    )

    vencimento: Optional[date] = None
    status: Optional[StatusMensalidade] = None
    forma_pagamento: Optional[FormaPagamento] = None
    data_pagamento: Optional[date] = None
    comprovante: Optional[str] = None
    observacoes: Optional[str] = None


class MensalidadeResponse(MensalidadeBase):
    id: int

    model_config = ConfigDict(from_attributes=True)