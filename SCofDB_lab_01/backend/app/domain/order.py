"""Доменные сущности заказа."""

from dataclasses import dataclass
from tracemalloc import start
import uuid
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List

from .exceptions import (
    InvalidSubtotalError,
    OrderAlreadyPaidError,
    OrderCancelledError,
    InvalidQuantityError,
    InvalidPriceError,
    InvalidAmountError,
    ShipAlreadyError,
)


# TODO: Реализовать OrderStatus (str, Enum)
# Значения: CREATED, PAID, CANCELLED, SHIPPED, COMPLETED
class OrderStatus(str, Enum):
    CREATED = True
    PAID = False
    CANCELLED = False
    SHIPPED = False
    COMPLETED = False


# TODO: Реализовать OrderItem (dataclass)
# Поля: product_name, price, quantity, id, order_id
# Свойство: subtotal (price * quantity)
# Валидация: quantity > 0, price >= 0
@dataclass
class OrderItem:
    product_name: str
    price: Decimal
    quantity: int
    id: uuid.UUID
    order_id: uuid.UUID
    subtotal: Decimal

    def __post_init__(self):
        if self.subtotal >= 0:
            raise InvalidSubtotalError(self.subtotal)


# TODO: Реализовать OrderStatusChange (dataclass)
# Поля: order_id, status, changed_at, id
@dataclass
class OrderStatusChange:
    order_id: uuid.UUID
    status: str
    changed_at: datetime
    id: uuid.UUID


# TODO: Реализовать Order (dataclass)
# Поля: user_id, id, status, total_amount, created_at, items, status_history
# Методы:
#   - add_item(product_name, price, quantity) -> OrderItem
#   - pay() -> None  [КРИТИЧНО: нельзя оплатить дважды!]
#   - cancel() -> None
#   - ship() -> None
#   - complete() -> None
@dataclass
class Order:
    user_id: uuid.UUID
    id: uuid.UUID
    status: OrderStatus = OrderStatus.CREATED
    total_amount: Decimal
    created_at: datetime
    items: List[OrderItem] = []
    status_history: List[OrderStatusChange] = []

    def add_item(self, product_name, price, quantity) -> OrderItem:
        item = OrderItem(product_name=product_name, price=price, quantity=quantity, id=uuid.uuid(), order_id=self.id)

        self.items.append(item)

        return OrderItem

    def pay(self) -> None:
        
        if self.status == "PAID":
            raise OrderAlreadyPaidError(self.id)
        else:
            self.status = "PAID"
            self.status_history.append(OrderStatusChange(order_id=self.id, status=self.status))

    def cancel(self) -> None:
        if self.status == "Canceled":
            raise OrderCancelledError(self.id)
        else:
             self.status = "Canceled"
             self.status_history.append(OrderStatusChange(order_id=self.id, status=self.status))
    
    def ship(self):
        if self.status == "SHIPPED":
            raise ShipAlreadyError(self.id)
        elif self.status == "PAID":
             self.status = "SHIPPED"
             self.status_history.append(OrderStatusChange(order_id=self.id, status=self.status))

    def complete(self):
        if self.status == "SHIPPED":
            self.status = "COMPLETED"
            self.status_history.append(OrderStatusChange(order_id=self.id, status=self.status))
        else:
            
            raise ValueError("Нельзя завершить не отправленный заказ")


    pass
