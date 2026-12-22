import csv
import psycopg

# НАСТРОЙКИ ПОДКЛЮЧЕНИЯ (замените на свои, если нужно)
DB_NAME = "sad_i_ogorod"
DB_USER = "postgres"
DB_PASS = "123"
DB_HOST = "localhost"
DB_PORT = "5432"

def main():
    try:
        # Подключаемся к БД
        conn = psycopg.connect(
            dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST, port=DB_PORT
        )
        cursor = conn.cursor()
        print("Успешно подключено к базе данных.")

        # 1. ОЧИЩАЕМ СТАРЫЕ ДАННЫЕ (чтобы при повторном запуске не было дублей)
        cursor.execute("""
            DROP TABLE IF EXISTS orders CASCADE;
            DROP TABLE IF EXISTS stock_items CASCADE;
            DROP TABLE IF EXISTS products CASCADE;
            DROP TABLE IF EXISTS variants CASCADE;
            DROP TABLE IF EXISTS users CASCADE;
        """)
        
        # 2. СОЗДАЕМ ТАБЛИЦЫ ЗАНОВО (упрощенные под CSV)
        cursor.execute("""
            CREATE TABLE users (
                user_id SERIAL PRIMARY KEY,
                last_name VARCHAR(100), first_name VARCHAR(100), middle_name VARCHAR(100),
                login VARCHAR(100), role VARCHAR(100)
            );
            CREATE TABLE variants (
                variant_id SERIAL PRIMARY KEY,
                name VARCHAR(100)
            );
            CREATE TABLE products (
                product_id SERIAL PRIMARY KEY,
                category VARCHAR(100), subcategory VARCHAR(100), image VARCHAR(255),
                name VARCHAR(200), manufacturer VARCHAR(100), description TEXT,
                material TEXT, price NUMERIC(10,2)
            );
            CREATE TABLE stock_items (
                stock_item_id SERIAL PRIMARY KEY,
                product_name VARCHAR(200), manufacturer VARCHAR(100),
                variant_name VARCHAR(100), quantity INTEGER, price NUMERIC(10,2)
            );
            CREATE TABLE orders (
                order_id INTEGER, order_date DATE, user_fio VARCHAR(200),
                category VARCHAR(100), product_name VARCHAR(200), manufacturer VARCHAR(100),
                variant_name VARCHAR(100), quantity INTEGER, price NUMERIC(10,2)
            );
        """)
        conn.commit()
        print("Таблицы созданы.")

        # 3. ИМПОРТ ПОЛЬЗОВАТЕЛЕЙ (Users_import.csv)
        with open("Users_import.csv", newline='', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            next(reader) # Пропускаем заголовок
            for row in reader:
                if row:
                    cursor.execute("""
                        INSERT INTO users (last_name, first_name, middle_name, login, role) 
                        VALUES (%s, %s, %s, %s, %s)
                    """, (row[0], row[1], row[2], row[3], row[4]))
        print("Пользователи импортированы.")

        # 4. ИМПОРТ ВАРИАНТОВ (Variants_import.csv)
        with open("Variants_import.csv", newline='', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if row:
                    cursor.execute("INSERT INTO variants (name) VALUES (%s)", (row[0],))
        print("Варианты импортированы.")

        # 5. ИМПОРТ ТОВАРОВ (Products_import.csv)
        # Используем csv.reader с кавычками по умолчанию (он сам разберет запятые внутри описания)
        with open("Products_import.csv", newline='', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if row:
                    price = float(row[7].replace(',', '.')) if row[7] else 0
                    cursor.execute("""
                        INSERT INTO products (category, subcategory, image, name, manufacturer, description, material, price)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (row[0], row[1], row[2], row[3], row[4], row[5], row[6], price))
        print("Товары импортированы.")

        # 6. ИМПОРТ ОСТАТКОВ (Stock_Items_import.csv)
        with open("Stock_Items_import.csv", newline='', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if row:
                    cursor.execute("""
                        INSERT INTO stock_items (product_name, manufacturer, variant_name, quantity, price)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (row[0], row[1], row[2], int(row[3]), float(row[4])))
        print("Остатки импортированы.")

        # 7. ИМПОРТ ЗАКАЗОВ (Orders_import.csv)
        with open("Orders_import.csv", newline='', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if row:
                    cursor.execute("""
                        INSERT INTO orders (order_id, order_date, user_fio, category, product_name, manufacturer, variant_name, quantity, price)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (int(row[0]), row[1], row[2], row[3], row[4], row[5], row[6], int(row[7]), float(row[8])))
        print("Заказы импортированы.")

        # Сохраняем изменения
        conn.commit()
        print("\nВСЕ ДАННЫЕ УСПЕШНО ИМПОРТИРОВАНЫ!")

        # Проверка (вывод количества строк)
        cursor.execute("SELECT COUNT(*) FROM products")
        print(f"Проверка: товаров в базе - {cursor.fetchone()[0]}")

    except Exception as e:
        print(f"Ошибка: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    main()