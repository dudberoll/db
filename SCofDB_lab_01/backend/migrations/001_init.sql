-- ============================================
-- Схема базы данных маркетплейса
-- ============================================

-- Включаем расширение UUID
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";


-- TODO: Создать таблицу order_statuses
-- Столбцы: status (PK), description
CREATE TABLE order_statuses (
    status TEXT Primary KEY, 
    description TEXT 
);

-- TODO: Вставить значения статусов
-- created, paid, cancelled, shipped, completed
INSERT INTO order_statuses (status, description) 
VALUES (CREATED, "Заказ создан"),
    (PAID, 'Заказ оплачен'),
    (CANCELLED, 'Заказ отменен'),
    (SHIPPED, 'Заказ доставляется'),
    (COMPLETED, 'Заказ завершен');


-- TODO: Создать таблицу users
-- Столбцы: id (UUID PK), email, name, created_at
-- Ограничения:
--   - email UNIQUE
--   - email NOT NULL и не пустой
--   - email валидный (regex через CHECK)

CREATE TABLE users (
    id UUID Primary KEY,
    email TEXT UNIQUE NOT NULL CHECK (email ~ '^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'),
    name TEXT,
    created_at TIMESTAMP
);

-- TODO: Создать таблицу orders
-- Столбцы: id (UUID PK), user_id (FK), status (FK), total_amount, created_at
-- Ограничения:
--   - user_id -> users(id)
--   - status -> order_statuses(status)
--   - total_amount >= 0

CREATE TABLE orders (
    id uuid Primary KEY,
    user_id UUID references users(id),
    status TEXT references order_statuses(status),
    total_amount INTEGER CHECK (total_amount >= 0),
    created_at TIMESTAMP
);


-- TODO: Создать таблицу order_items
-- Столбцы: id (UUID PK), order_id (FK), product_name, price, quantity
-- Ограничения:
--   - order_id -> orders(id) CASCADE
--   - price >= 0
--   - quantity > 0
--   - product_name не пустой
CREATE TABLE order_items (
    id UUID Primary KEY,
    order_id UUID references orders(id),
    product_name TEXT NOT NULL,
    price DECIMAL CHECK (price >= 0),
    quantity INTEGER CHECK (quantity > 0)
);


-- TODO: Создать таблицу order_status_history
-- Столбцы: id (UUID PK), order_id (FK), status (FK), changed_at
-- Ограничения:
--   - order_id -> orders(id) CASCADE
--   - status -> order_statuses(status)
CREATE TABLE order_status_history (
    id UUID Primary KEY,
    order_id UUID references orders(id) ON DELETE CASCADE,
    status TEXT references order_statuses(status),
    changed_at TIMESTAMP
);

-- ============================================
-- КРИТИЧЕСКИЙ ИНВАРИАНТ: Нельзя оплатить заказ дважды
-- ============================================
-- TODO: Создать функцию триггера check_order_not_already_paid()
-- При изменении статуса на 'paid' проверить что его нет в истории
-- Если есть - RAISE EXCEPTION
CREATE FUNCTION check_order_not_already_paid() RETURNS TRIGGER AS $$
    BEGIN
        IF OLD.status = 'PAID'
            RAISE EXCEPTION 'заказ уже оплачен'
        END IF;
    END;
$$ LANGUAGE plpgsql;



-- TODO: Создать триггер trigger_check_order_not_already_paid
-- BEFORE UPDATE ON orders FOR EACH ROW

CREATE TRIGGER trigger_check_order_not_already_paid
BEFORE UPDATE ON orders 
FOR EACH ROW
EXECUTE FUNCTION check_order_not_already_paid();
-- ============================================
-- БОНУС (опционально)
-- ============================================
-- TODO: Триггер автоматического пересчета total_amount
-- TODO: Триггер автоматической записи в историю при изменении статуса
-- TODO: Триггер записи начального статуса при создании заказа

