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


def run_select_query(cursor, title, query, params=None):
    cursor.execute(query, params or ())
    rows = cursor.fetchall()
    headers = [desc[0] for desc in cursor.description]

    print(f"\n{title}")
    if rows:
        print(tabulate(rows, headers=headers, tablefmt="grid"))
    else:
        print("Немає даних для відображення.")


def query_1_cash_sales(cursor):
    query = """
        SELECT
            s.sale_id,
            s.sale_date,
            c.company_name,
            p.product_name,
            s.quantity_sold,
            p.price,
            s.discount,
            s.payment_form,
            s.delivery_required,
            s.delivery_cost
        FROM sales s
        JOIN clients c ON s.client_id = c.client_id
        JOIN products p ON s.product_id = p.product_id
        WHERE s.payment_form = 'готівковий'
        ORDER BY c.company_name ASC, s.sale_date ASC;
    """
    run_select_query(
        cursor,
        "1. Усі продажі, оплачені готівкою, відсортовані за назвою клієнта",
        query
    )


def query_2_delivery_sales(cursor):
    query = """
        SELECT
            s.sale_id,
            s.sale_date,
            c.company_name,
            p.product_name,
            s.quantity_sold,
            s.discount,
            s.delivery_required,
            s.delivery_cost
        FROM sales s
        JOIN clients c ON s.client_id = c.client_id
        JOIN products p ON s.product_id = p.product_id
        WHERE s.delivery_required = TRUE
        ORDER BY s.sale_date ASC;
    """
    run_select_query(
        cursor,
        "2. Усі продажі, по яких потрібна була доставка",
        query
    )


def query_3_client_totals(cursor):
    query = """
        SELECT
            c.company_name AS client_name,
            ROUND(SUM(p.price * s.quantity_sold + s.delivery_cost), 2) AS total_without_discount,
            ROUND(SUM((p.price * s.quantity_sold) * (1 - s.discount / 100.0) + s.delivery_cost), 2) AS total_with_discount
        FROM sales s
        JOIN clients c ON s.client_id = c.client_id
        JOIN products p ON s.product_id = p.product_id
        GROUP BY c.company_name
        ORDER BY c.company_name;
    """
    run_select_query(
        cursor,
        "3. Сума та сума з урахуванням знижки для кожного клієнта",
        query
    )


def query_4_sales_by_client(cursor):
    client_name = input("Введіть назву клієнта для пошуку покупок: ").strip()

    query = """
        SELECT
            s.sale_id,
            s.sale_date,
            c.company_name,
            p.product_name,
            s.quantity_sold,
            p.price,
            s.discount,
            s.payment_form,
            s.delivery_required,
            s.delivery_cost,
            ROUND((p.price * s.quantity_sold) * (1 - s.discount / 100.0) + s.delivery_cost, 2) AS total_to_pay
        FROM sales s
        JOIN clients c ON s.client_id = c.client_id
        JOIN products p ON s.product_id = p.product_id
        WHERE c.company_name ILIKE %s
        ORDER BY s.sale_date ASC;
    """
    run_select_query(
        cursor,
        "4. Усі покупки вказаного клієнта",
        query,
        (client_name,)
    )


def query_5_sales_count_per_client(cursor):
    query = """
        SELECT
            c.company_name AS client_name,
            COUNT(s.sale_id) AS purchases_count
        FROM clients c
        LEFT JOIN sales s ON c.client_id = s.client_id
        GROUP BY c.company_name
        ORDER BY c.company_name;
    """
    run_select_query(
        cursor,
        "5. Кількість покупок, які скоїв кожен клієнт",
        query
    )


def query_6_payment_totals_by_client(cursor):
    query = """
        SELECT
            c.company_name AS client_name,
            ROUND(SUM(
                CASE
                    WHEN s.payment_form = 'готівковий'
                    THEN (p.price * s.quantity_sold) * (1 - s.discount / 100.0) + s.delivery_cost
                    ELSE 0
                END
            ), 2) AS cash_total,
            ROUND(SUM(
                CASE
                    WHEN s.payment_form = 'безготівковий'
                    THEN (p.price * s.quantity_sold) * (1 - s.discount / 100.0) + s.delivery_cost
                    ELSE 0
                END
            ), 2) AS non_cash_total
        FROM clients c
        LEFT JOIN sales s ON c.client_id = s.client_id
        LEFT JOIN products p ON s.product_id = p.product_id
        GROUP BY c.company_name
        ORDER BY c.company_name;
    """
    run_select_query(
        cursor,
        "6. Сума, яку сплатив кожен клієнт за готівковим та безготівковим розрахунком",
        query
    )


def main():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        query_1_cash_sales(cursor)
        query_2_delivery_sales(cursor)
        query_3_client_totals(cursor)
        query_4_sales_by_client(cursor)
        query_5_sales_count_per_client(cursor)
        query_6_payment_totals_by_client(cursor)

    except Exception as error:
        print("Помилка під час виконання запитів:")
        print(error)

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()