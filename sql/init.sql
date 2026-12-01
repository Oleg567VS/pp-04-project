-- Структура и тестовые данные базы данных up11_db
CREATE TABLE roles (
    id SERIAL PRIMARY KEY,
    role_name VARCHAR(100) NOT NULL
);

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    middle_name VARCHAR(100),
    login VARCHAR(100) NOT NULL UNIQUE,
    role_id INT REFERENCES roles(id)
);

CREATE TABLE manufactures (
    id SERIAL PRIMARY KEY,
    manufacture_name VARCHAR(100) NOT NULL
);

CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL
);

CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    category_id INT REFERENCES categories(id),
    subcategory VARCHAR(100),
    img VARCHAR(100),
    product_name VARCHAR(100) NOT NULL,
    manufacturer_id INT REFERENCES manufactures(id),
    base_price NUMERIC(10, 2)
);

CREATE TABLE variants (
    id SERIAL PRIMARY KEY,
    value VARCHAR(50) NOT NULL
);

CREATE TABLE stock_items (
    id SERIAL PRIMARY KEY,
    product_id INT REFERENCES products(id),
    variant_id INT REFERENCES variants(id),
    quantity INT CHECK (quantity >= 0),
    price NUMERIC(10, 2) CHECK (price > 0)
);

CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    order_date DATE NOT NULL,
    user_id INT REFERENCES users(id)
);

CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(id),
    stock_item_id INT REFERENCES stock_items(id),
    quantity INT CHECK (quantity > 0),
    price NUMERIC(10, 2) CHECK (price > 0)
);

-- Роли системы
INSERT INTO roles (role_name) VALUES ('Гость'), ('Пользователь'), ('Менеджер'), ('Администратор');

-- Пользователи (вход только по логину)
INSERT INTO users (first_name, last_name, middle_name, login, role_id) VALUES
('Иван', 'Иванов', 'Иванович', 'ivanov', 2),
('Мария', 'Петрова', 'Сергеевна', 'petrova', 3),
('Алексей', 'Сидоров', 'Николаевич', 'admin', 4);

-- Производители
INSERT INTO manufactures (manufacture_name) VALUES ('Apple'), ('Samsung'), ('Xiaomi');

-- Категории
INSERT INTO categories (category_name) VALUES ('Смартфоны'), ('Ноутбуки'), ('Наушники');

-- Товары (img — имя файла в resources, при отсутствии будет заглушка)
INSERT INTO products (category_id, subcategory, img, product_name, manufacturer_id, base_price) VALUES
(1, 'флагман', 'phone_1.png', 'iPhone 15', 1, 79990),
(1, 'флагман', '', 'Galaxy S24', 2, 69990),
(1, 'бюджет', 'phone_3.png', 'Redmi Note 13', 3, 19990),
(2, 'игровой', '', 'MacBook Air', 1, 99990),
(3, 'накладные', 'head_1.png', 'AirPods Pro', 1, 19990),
(3, 'вкладыши', 'head_2.png', 'Galaxy Buds', 2, 9990);

-- Варианты комплектации
INSERT INTO variants (value) VALUES ('64 ГБ'), ('128 ГБ'), ('256 ГБ'), ('проводные');

-- Складские остатки (позиция 4 — quantity = 0 для голубой подсветки)
INSERT INTO stock_items (product_id, variant_id, quantity, price) VALUES
(1, 2, 10, 79990),
(2, 2, 5, 69990),
(3, 1, 20, 19990),
(4, 3, 0, 99990),
(5, 1, 15, 19990),
(6, 2, 8, 9990);

-- Заказ за последние 30 дней: товар №1 получит заказы и НЕ получит скидку 25%
INSERT INTO orders (order_date, user_id) VALUES (CURRENT_DATE - 10, 1);
INSERT INTO order_items (order_id, stock_item_id, quantity, price) VALUES (1, 1, 1, 79990);

-- Старый заказ (больше 30 дней назад) — не влияет на скидку
INSERT INTO orders (order_date, user_id) VALUES (CURRENT_DATE - 60, 1);
INSERT INTO order_items (order_id, stock_item_id, quantity, price) VALUES (2, 3, 2, 19990);
