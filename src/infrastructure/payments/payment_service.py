"""Proveedor de pagos desacoplado de la orden."""

from __future__ import annotations

from dataclasses import dataclass

from src.domain.entities import Order


@dataclass(slots=True)
class PaymentResult:
    """Resultado del procesamiento de un pago."""

    approved: bool
    transaction_id: str
    provider: str = "local"


class PaymentGateway:
    """Contrato para procesar pagos."""

    def charge(self, order: Order) -> PaymentResult:
        raise NotImplementedError


class LocalPaymentGateway(PaymentGateway):
    """Gateway local de pagos para desarrollo y pruebas."""

    def charge(self, order: Order) -> PaymentResult:
        return PaymentResult(approved=True, transaction_id=f"tx-{order.user_id}-{order.id or 'new'}")
