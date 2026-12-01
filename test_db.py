import os
import psycopg2

# === Впишите свои данные ===
DB_NAME = "fish"      # имя вашей базы
DB_USER = "postgres"     # обычно postgres
DB_PASSWORD = "1234"
DB_HOST = "localhost"
DB_PORT = "5432"

print("1) Проверка рабочей папки:")
print("   Папка запуска:", os.getcwd())
if os.path.exists("catalog.py"):
    size = os.path.getsize("catalog.py")
    with open("catalog.py", "r", encoding="utf-8") as f:
        text = f.read()
    if "Товары не найдены" in text:
        version = "НОВАЯ версия catalog.py"
    else:
        version = "СТАРАЯ версия catalog.py"
    print(f"   catalog.py найден, размер {size} байт — {version}")
else:
    print("   catalog.py НЕ найден в этой папке!")

print("2) Проверка подключения к БД:")
try:
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
    )
    print("   Подключение успешно")
except Exception as e:
    print("   ОШИБКА подключения:", e)
    raise SystemExit

cur = conn.cursor()

print("3) Сколько товаров в базе:")
cur.execute("SELECT COUNT(*) FROM products;")
print("   products:", cur.fetchone()[0])

cur.execute("SELECT COUNT(*) FROM stock_items;")
print("   stock_items:", cur.fetchone()[0])

print("4) Пробный запрос каталога:")
try:
    cur.execute("""
        SELECT
            p.id,
            p.product_name,
            c.category_name,
            m.manufacture_name,
            p.base_price,
            COALESCE(SUM(si.quantity), 0) AS total_quantity
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        LEFT JOIN manufactures m ON p.manufacturer_id = m.id
        LEFT JOIN stock_items si ON si.product_id = p.id
        GROUP BY p.id, p.product_name, c.category_name, m.manufacture_name, p.base_price
        ORDER BY p.id;
    """)
    rows = cur.fetchall()
    print("   Найдено товаров:", len(rows))
    for row in rows[:5]:
        print("  ", row)
except Exception as e:
    print("   ОШИБКА запроса:", e)

conn.close()
