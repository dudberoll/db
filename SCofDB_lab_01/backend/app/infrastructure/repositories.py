"""Реализация репозиториев с использованием SQLAlchemy."""

from ast import stmt
import select
from tkinter import INSERT
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional, List

from SCofDB_lab_01.backend.app.domain import user
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.user import User
from app.domain.order import Order, OrderItem, OrderStatus, OrderStatusChange


class UserRepository:
    """Репозиторий для User."""

    def __init__(self, session: AsyncSession):
        self.session = session

    # TODO: Реализовать save(user: User) -> None
    # Используйте INSERT ... ON CONFLICT DO UPDATE
    async def save(self, user: User) -> None:
        user_data = {
            'id': user.id,
            'email': user.email,
            'name': user.name,
            'created_at': user.created_at
        }

        stmt = text(
            """
            INSERT INTO users VALUES (:id, :email, :name, :created_at) 
            ON CONFLICT DO UPDATE 
            email = EXCLUDED.email
            name = EXCLUDED.name
            created_at = EXCLUDED.created_at
            """
        )
        
        self.session.execute(stmt, user_data)
        
        #raise NotImplementedError("TODO: Реализовать UserRepository.save")

    # TODO: Реализовать find_by_id(user_id: UUID) -> Optional[User]
    async def find_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        stmt = text(
            """
            SELECT (id, email, name, created_at) FROM users 
            WHERE id = :user_id" 
            """
        )
        ans = await self.session.execute(stmt, {"user_id": user_id} )
        if ans is not None:
            
            return User(
                 email= ans.email, name=ans.name, id=ans.id, created_at=ans.created_at
            )
        return None
        #raise NotImplementedError("TODO: Реализовать UserRepository.find_by_id")

    # TODO: Реализовать find_by_email(email: str) -> Optional[User]
    async def find_by_email(self, email: str) -> Optional[User]:
        stmt = text("""
        SELECT id, email, name, created_at FROM users 
        WHERE email = :email" 
        """)
        email = str(self.email)
        ans = await self.session.execute(stmt, email)
        if ans is not None:
            
            return User(
                 email= ans.email, name=ans.name, id=ans.id, created_at=ans.created_at
            )
        return None
        raise NotImplementedError("TODO: Реализовать UserRepository.find_by_email")

    # TODO: Реализовать find_all() -> List[User]
    async def find_all(self) -> List[User]:
        users = []
        stmt = text("""
        SELECT * FROM users
        """)
        ans = await self.session.execute(stmt)
        ans = ans.all()
        if ans == []:
            return users
        for a in ans:
            users.append(User(
                email= a.email, name=a.name, id=a.id, created_at=a.created_at
            ))
        return users
        #raise NotImplementedError("TODO: Реализовать UserRepository.find_all")


class OrderRepository:
    """Репозиторий для Order."""

    def __init__(self, session: AsyncSession):
        self.session = session

    # TODO: Реализовать save(order: Order) -> None
    # Сохранить заказ, товары и историю статусов
    async def save(self, order: Order) -> None:
        # id (UUID PK), user_id (FK), status (FK), total_amount, created_at
        # Сохранить заказ
        order_stmt = text(
            """
            INSERT INTO orders 
            VALUES (:id, :user_id, :status, :total_amount, :created_at)
            ON CONFLICT (id) DO UPDATE SET
            user_id = EXCLUDED.user_id,
            status = EXCLUDED.status,
            total_amount = EXCLUDED.total_amount,
            created_at = EXCLUDED.created_at
            """
        )
        order_params = {
            "id": order.id,
            "user_id" : order.user_id,
            "status" : order.status,
            "total_amount" : order.total_amount,
            "created_at" : order.created_at
         }
        ans = await self.session.execute(order_stmt, order_params) 
        ans = ans.all()
        
        # сохранить товары 
        order_items_stmt = text("""
        DELETE FROM order_items 
        WHERE order_id := order_id
        """) 
        await self.session.execute(order_items_stmt, {"order_id": order.id})
        item_stmt = text(
            """
            INSERT INTO items 
            VALUES (:id, :order_id, :product_name, :price, :quantity)
            """
        )
        for item in order.items:
            item_params = {
            "id": item.id,
            "order_id": order.id, 
            "product_name": item.product_name,
            "price": item.price,
            "quantity" : item.quantity}

            await self.session.execute(item_stmt, item_params)

        # сохранить историю 

        history_stmt = text(
            """
            INSERT INTO order_status_history 
            VALUES (:id, :order_id, :status, :changed_at)
            """
        )

        for history in order.status_history:
            history_params = {
            "id": history.id,
            "order_id": order.id,
            "status": history.status,
            "changed_at": history.changed_at}

            await self.session.execute(history_stmt, history_params)


        #raise NotImplementedError("TODO: Реализовать OrderRepository.save")

    # TODO: Реализовать find_by_id(order_id: UUID) -> Optional[Order]
    # Загрузить заказ со всеми товарами и историей
    # Используйте object.__new__(Order) чтобы избежать __post_init__
    async def find_by_id(self, order_id: uuid.UUID) -> Optional[Order]:
        order_stmt = text(
            """
            SELECT id, user_id, status, total_amount, created_at
            FROM orders
            WHERE id := order_id
            """
        )
        find_order_params = {
            "id": order_id
        }

        ans = await self.session.execute(order_stmt, find_order_params)
        ans = ans.one()

        if ans is None:
            return None

        item_stmt = text(
            """
            SELECT FROM id, order_id, product_name, price, quantity, subtotal
            FROM order_items 
            WHERE order_id := order_id
            """
        )
        find_items_params = {
            "order_id": order_id
        }

        items_ans = await self.session.execute(item_stmt, find_items_params)

        items_ans = items_ans.all()

        order_items = []
        for item in items_ans:
            order_items.append(OrderItem(
                product_name=item.id,
                order_id=order_id,
                price=item.price,
                quantity=item.quantity
            ))

        history_stmt = text("""
        SELECT id, order_id, status, changed_at
        FROM order_status_history
        WHERE order_id := order id
        """)


        history_ans = await self.session.execute(history_stmt,find_items_params)
        history_ans = history_ans.all()

        history = []
        for hist in history_ans:
            history.append(OrderStatusChange(
                id=hist.id,
                order_id=order_id,
                status=hist.status,
                changed_at=hist.changed_at
            ))

        order = object.__new__(Order)

        order.user_id = ans.user_id
        order.id = ans.id
        order.status = ans.status
        order.total_amount = ans.total_amount
        order.created_at = ans.created_at
        order.items = order_items
        order.status_history = history



        #raise NotImplementedError("TODO: Реализовать OrderRepository.find_by_id")

    # TODO: Реализовать find_by_user(user_id: UUID) -> List[Order]
    async def find_by_user(self, user_id: uuid.UUID) -> List[Order]:

        stmt = text(
            """
            SELECT id FROM orders
            WHERE id := user_id
            """
        )

        find_params = {
            "user_id": user_id
        }

        ans =  await self.session.execute(stmt, find_params)
        ans = ans.all()

        orders = []

        for orders in ans:
            order = await self.find_by_id(orders.id)
            orders.append(order)
        
        return orders

        #raise NotImplementedError("TODO: Реализовать OrderRepository.find_by_user")

    # TODO: Реализовать find_all() -> List[Order]
    async def find_all(self) -> List[Order]:
        stmt = text(
            """
            SELECT id FROM orders
            """
        )
        
        ans =  await self.session.execute(stmt)
        ans = ans.all()

        all_orders = []
        for order_id in ans:
            order = await self.find_by_id(order_id=order_id.id)
            all_orders.append(order)

        return all_orders
        #raise NotImplementedError("TODO: Реализовать OrderRepository.find_all")
