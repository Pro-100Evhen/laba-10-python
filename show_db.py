import os
import psycopg2
from dotenv import load_dotenv
from tabulate import tabulate

load_dotenv()


def get_connection():
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
    )


def get_tables(cursor):
    cursor.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        ORDER BY table_name;
    """)
    return [row[0] for row in cursor.fetchall()]


def show_table_structure(cursor, table_name):
    cursor.execute("""
        SELECT
            column_name,
            data_type,
            is_nullable,
            column_default
        FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = %s
        ORDER BY ordinal_position;
    """, (table_name,))
    rows = cursor.fetchall()

    print(f"\nСтруктура таблиці: {table_name}")
    print(tabulate(
        rows,
        headers=["column_name", "data_type", "is_nullable", "column_default"],
        tablefmt="grid"
    ))


def show_table_constraints(cursor, table_name):
    cursor.execute("""
        SELECT
            tc.constraint_name,
            tc.constraint_type
        FROM information_schema.table_constraints tc
        WHERE tc.table_schema = 'public' AND tc.table_name = %s
        ORDER BY tc.constraint_type, tc.constraint_name;
    """, (table_name,))
    rows = cursor.fetchall()

    print(f"\nОбмеження таблиці: {table_name}")
    if rows:
        print(tabulate(
            rows,
            headers=["constraint_name", "constraint_type"],
            tablefmt="grid"
        ))
    else:
        print("Обмеження не знайдено.")


def show_table_data(cursor, table_name):
    cursor.execute(f"SELECT * FROM {table_name} ORDER BY 1;")
    rows = cursor.fetchall()
    headers = [desc[0] for desc in cursor.description]

    print(f"\nДані таблиці: {table_name}")
    if rows:
        print(tabulate(rows, headers=headers, tablefmt="grid"))
    else:
        print("Таблиця порожня.")


def main():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        tables = get_tables(cursor)

        print("Список таблиць бази даних:")
        for table_name in tables:
            print(f"- {table_name}")

        for table_name in tables:
            print("\n" + "=" * 100)
            show_table_structure(cursor, table_name)
            show_table_constraints(cursor, table_name)
            show_table_data(cursor, table_name)
            print("=" * 100)

    except Exception as error:
        print("Помилка під час виведення структури та даних таблиць:")
        print(error)

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()