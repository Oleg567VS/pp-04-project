# Модуль работы с БД: пул соединений и запросы (пара 32)
import psycopg2
from psycopg2 import pool

# === Впишите свои данные ===
DB_NAME = "fish"
DB_USER = "postgres"
DB_PASSWORD = "1234"
DB_HOST = "localhost"
DB_PORT = "5432"

connection_pool = None


def init_pool():
    # Создаём пул соединений
    global connection_pool
    try:
        connection_pool = pool.SimpleConnectionPool(
            1, 5,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT
        )
    except psycopg2.Error as error:
        print(f"Ошибка подключения к БД: {error}")


def get_connection():
    return connection_pool.getconn()


def put_connection(connection):
    connection_pool.putconn(connection)


def check_login(login):
    # Авторизация по логину без пароля (пара 35)
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT u.id, u.role_id, r.role_name, u.last_name, "
            "u.first_name, u.middle_name "
            "FROM users u LEFT JOIN roles r ON r.id = u.role_id "
            "WHERE u.login = %s",
            (login,)
        )
        return cursor.fetchone()
    except psycopg2.Error as error:
        print(f"Ошибка авторизации: {error}")
        return None
    finally:
        put_connection(connection)


def get_categories():
    # Категории для фильтра (пара 42)
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT id, category_name FROM categories ORDER BY category_name"
        )
        return cursor.fetchall()
    except psycopg2.Error as error:
        print(f"Ошибка запроса категорий: {error}")
        return []
    finally:
        put_connection(connection)


def get_products(search_text, category_id, sort_mode):
    # Каталог с поиском, фильтром и сортировкой (пары 33, 42)
    query = (
        "SELECT p.id, p.product_name, c.category_name, m.manufacture_name, "
        "p.subcategory, p.base_price, p.img, "
        "COALESCE(SUM(si.quantity), 0) AS total_quantity "
        "FROM products p "
        "LEFT JOIN categories c ON c.id = p.category_id "
        "LEFT JOIN manufactures m ON m.id = p.manufacturer_id "
        "LEFT JOIN stock_items si ON si.product_id = p.id"
    )
    conditions = []
    params = []
    if category_id is not None:
        conditions.append("p.category_id = %s")
        params.append(category_id)
    if search_text:
        conditions.append(
            "(p.product_name ILIKE %s OR p.subcategory ILIKE %s)"
        )
        like_pattern = "%" + search_text + "%"
        params.append(like_pattern)
        params.append(like_pattern)
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += (
        " GROUP BY p.id, p.product_name, c.category_name, "
        "m.manufacture_name, p.subcategory, p.base_price, p.img"
    )
    if sort_mode == "asc":
        query += " ORDER BY p.base_price ASC"
    elif sort_mode == "desc":
        query += " ORDER BY p.base_price DESC"
    else:
        query += " ORDER BY p.id"
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()
    except psycopg2.Error as error:
        print(f"Ошибка запроса каталога: {error}")
        return None
    finally:
        put_connection(connection)


def has_recent_orders(product_id, days=30):
    # Проверка заказов за последние 30 дней (алгоритм скидки, пары 29-30)
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT 1 FROM order_items oi "
            "JOIN orders o ON o.id = oi.order_id "
            "JOIN stock_items si ON si.id = oi.stock_item_id "
            "WHERE si.product_id = %s "
            "AND o.order_date >= CURRENT_DATE - %s LIMIT 1",
            (product_id, days)
        )
        return cursor.fetchone() is not None
    except psycopg2.Error as error:
        print(f"Ошибка проверки заказов: {error}")
        return True
    finally:
        put_connection(connection)


def create_order(user_id, product_id, quantity):
    # Оформление заказа с записью в orders и order_items
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT id, price FROM stock_items "
            "WHERE product_id = %s AND quantity >= %s "
            "ORDER BY id LIMIT 1",
            (product_id, quantity)
        )
        stock_row = cursor.fetchone()
        if stock_row is None:
            connection.rollback()
            return False
        stock_item_id = stock_row[0]
        price = stock_row[1]
        cursor.execute(
            "INSERT INTO orders (order_date, user_id) "
            "VALUES (CURRENT_DATE, %s) RETURNING id",
            (user_id,)
        )
        order_id = cursor.fetchone()[0]
        cursor.execute(
            "INSERT INTO order_items (order_id, stock_item_id, quantity, price) "
            "VALUES (%s, %s, %s, %s)",
            (order_id, stock_item_id, quantity, price)
        )
        cursor.execute(
            "UPDATE stock_items SET quantity = quantity - %s WHERE id = %s",
            (quantity, stock_item_id)
        )
        connection.commit()
        return True
    except psycopg2.Error as error:
        print(f"Ошибка оформления заказа: {error}")
        connection.rollback()
        return False
    finally:
        put_connection(connection)


def get_orders():
    # Список заказов для менеджера и администратора
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT o.id, o.order_date, "
            "COALESCE(u.last_name || ' ' || u.first_name, '—'), "
            "COALESCE(SUM(oi.price * oi.quantity), 0) "
            "FROM orders o "
            "LEFT JOIN users u ON u.id = o.user_id "
            "LEFT JOIN order_items oi ON oi.order_id = o.id "
            "GROUP BY o.id, o.order_date, u.last_name, u.first_name "
            "ORDER BY o.id"
        )
        return cursor.fetchall()
    except psycopg2.Error as error:
        print(f"Ошибка запроса заказов: {error}")
        return []
    finally:
        put_connection(connection)


def delete_order(order_id):
    # Удаление заказа (менеджер, пара 45)
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "DELETE FROM order_items WHERE order_id = %s", (order_id,)
        )
        cursor.execute("DELETE FROM orders WHERE id = %s", (order_id,))
        connection.commit()
    except psycopg2.Error as error:
        print(f"Ошибка удаления заказа: {error}")
        connection.rollback()
    finally:
        put_connection(connection)


def update_order_item(order_id, quantity):
    # Правка количества в составе заказа (администратор)
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE order_items SET quantity = %s "
            "WHERE order_id = %s",
            (quantity, order_id)
        )
        connection.commit()
    except psycopg2.Error as error:
        print(f"Ошибка правки заказа: {error}")
        connection.rollback()
    finally:
        put_connection(connection)
