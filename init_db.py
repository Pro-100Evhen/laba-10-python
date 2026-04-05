import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()


CLIENTS_DATA = [
    (
        "ТОВ ТехноСвіт",
        "юридична особа",
        "м. Київ, вул. Хрещатик, 15",
        "+380671112233",
        "Петренко Іван",
        "UA12345678901234567890123456",
    ),
    (
        "ПП МобіСервіс",
        "юридична особа",
        "м. Львів, вул. Шевченка, 28",
        "+380501234567",
        "Коваль Олена",
        "UA22345678901234567890123456",
    ),
    (
        "ФОП Іваненко О.О.",
        "фізична особа",
        "м. Одеса, вул. Дерибасівська, 7",
        "+380931234567",
        "Іваненко Олександр",
        "UA32345678901234567890123456",
    ),
    (
        "ТОВ Офіс Плюс",
        "юридична особа",
        "м. Харків, просп. Науки, 45",
        "+380661234567",
        "Сидоренко Марія",
        "UA42345678901234567890123456",
    ),
]

PRODUCTS_DATA = [
    ("Ноутбук Lenovo IdeaPad", 28000.00, 15),
    ("Миша Logitech M185", 650.00, 40),
    ("Клавіатура Keychron K2", 3200.00, 20),
    ("Монітор Samsung 24", 7200.00, 12),
    ("Принтер HP LaserJet", 8900.00, 8),
    ("Смартфон Samsung Galaxy A55", 16500.00, 18),
    ("Флешка Kingston 64GB", 420.00, 60),
    ("Навушники Sony WH-CH520", 2100.00, 25),
    ("Павербанк Xiaomi 20000", 1500.00, 30),
    ("Вебкамера Logitech C270", 1300.00, 22),
]

SALES_DATA = [
    ("2026-03-01", 1, 1, 1, 10, "готівковий", True, 250.00),
    ("2026-03-02", 2, 2, 3, 5, "безготівковий", False, 0.00),
    ("2026-03-03", 3, 6, 1, 7, "готівковий", True, 200.00),
    ("2026-03-04", 4, 4, 2, 12, "безготівковий", True, 180.00),
    ("2026-03-05", 1, 3, 2, 5, "готівковий", False, 0.00),
    ("2026-03-06", 2, 5, 1, 15, "безготівковий", True, 220.00),
    ("2026-03-07", 3, 7, 5, 3, "готівковий", False, 0.00),
    ("2026-03-08", 4, 8, 2, 20, "безготівковий", True, 150.00),
    ("2026-03-09", 1, 9, 3, 8, "готівковий", True, 170.00),
    ("2026-03-10", 2, 10, 2, 6, "безготівковий", False, 0.00),
    ("2026-03-11", 3, 4, 1, 9, "готівковий", True, 210.00),
    ("2026-03-12", 4, 1, 1, 11, "безготівковий", False, 0.00),
    ("2026-03-13", 1, 6, 2, 4, "готівковий", True, 190.00),
    ("2026-03-14", 2, 8, 1, 13, "безготівковий", True, 160.00),
    ("2026-03-15", 3, 2, 4, 7, "готівковий", False, 0.00),
    ("2026-03-16", 4, 3, 2, 18, "безготівковий", True, 140.00),
    ("2026-03-17", 1, 5, 1, 5, "готівковий", False, 0.00),
    ("2026-03-18", 2, 9, 2, 14, "безготівковий", True, 230.00),
    ("2026-03-19", 3, 10, 3, 10, "готівковий", True, 175.00),
]


def get_connection():
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
    )


def drop_tables(cursor):
    cursor.execute("DROP TABLE IF EXISTS sales CASCADE;")
    cursor.execute("DROP TABLE IF EXISTS products CASCADE;")
    cursor.execute("DROP TABLE IF EXISTS clients CASCADE;")


def create_tables(cursor):
    cursor.execute("""
        CREATE TABLE clients (
            client_id SERIAL PRIMARY KEY,
            company_name VARCHAR(150) NOT NULL,
            client_type VARCHAR(20) NOT NULL
                CHECK (client_type IN ('юридична особа', 'фізична особа')),
            address VARCHAR(200) NOT NULL,
            phone VARCHAR(20) NOT NULL
                CHECK (phone ~ '^\\+380[0-9]{9}$'),
            contact_person VARCHAR(100) NOT NULL,
            bank_account VARCHAR(34) NOT NULL UNIQUE
                CHECK (char_length(bank_account) BETWEEN 27 AND 34)
        );
    """)

    cursor.execute("""
        CREATE TABLE products (
            product_id SERIAL PRIMARY KEY,
            product_name VARCHAR(150) NOT NULL,
            price NUMERIC(10, 2) NOT NULL
                CHECK (price > 0),
            stock_quantity INTEGER NOT NULL DEFAULT 0
                CHECK (stock_quantity >= 0)
        );
    """)

    cursor.execute("""
        CREATE TABLE sales (
            sale_id SERIAL PRIMARY KEY,
            sale_date DATE NOT NULL,
            client_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity_sold INTEGER NOT NULL
                CHECK (quantity_sold > 0),
            discount INTEGER NOT NULL
                CHECK (discount BETWEEN 3 AND 20),
            payment_form VARCHAR(20) NOT NULL
                CHECK (payment_form IN ('готівковий', 'безготівковий')),
            delivery_required BOOLEAN NOT NULL DEFAULT FALSE,
            delivery_cost NUMERIC(10, 2) NOT NULL DEFAULT 0
                CHECK (delivery_cost >= 0),
            CONSTRAINT fk_sales_client
                FOREIGN KEY (client_id)
                REFERENCES clients(client_id)
                ON UPDATE CASCADE
                ON DELETE RESTRICT,
            CONSTRAINT fk_sales_product
                FOREIGN KEY (product_id)
                REFERENCES products(product_id)
                ON UPDATE CASCADE
                ON DELETE RESTRICT,
            CONSTRAINT chk_delivery_cost
                CHECK (
                    (delivery_required = FALSE AND delivery_cost = 0)
                    OR
                    (delivery_required = TRUE AND delivery_cost >= 0)
                )
        );
    """)


def insert_clients(cursor):
    cursor.executemany("""
        INSERT INTO clients (
            company_name,
            client_type,
            address,
            phone,
            contact_person,
            bank_account
        )
        VALUES (%s, %s, %s, %s, %s, %s);
    """, CLIENTS_DATA)


def insert_products(cursor):
    cursor.executemany("""
        INSERT INTO products (
            product_name,
            price,
            stock_quantity
        )
        VALUES (%s, %s, %s);
    """, PRODUCTS_DATA)


def insert_sales(cursor):
    cursor.executemany("""
        INSERT INTO sales (
            sale_date,
            client_id,
            product_id,
            quantity_sold,
            discount,
            payment_form,
            delivery_required,
            delivery_cost
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
    """, SALES_DATA)


def print_counts(cursor):
    tables = ["clients", "products", "sales"]

    for table_name in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
        count = cursor.fetchone()[0]
        print(f"{table_name}: {count} записів")


def main():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        drop_tables(cursor)
        create_tables(cursor)

        insert_clients(cursor)
        insert_products(cursor)
        insert_sales(cursor)

        connection.commit()

        print("Базу даних успішно ініціалізовано.")
        print_counts(cursor)

    except Exception as error:
        if connection is not None:
            connection.rollback()
        print("Помилка під час створення таблиць або вставки даних:")
        print(error)

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()