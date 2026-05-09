import mysql.connector
from contextlib import contextmanager
from .logging_setup import setup_logger


logger = setup_logger('db_helper')


@contextmanager
def get_db_cursor(commit=False):
    connection = mysql.connector.connect(
        host="localhost",
        user="user1",
        password="123e4",
        database="expense_manager"
    )

    cursor = connection.cursor(dictionary=True, buffered=True)
    yield cursor
    if commit:
        connection.commit()
    cursor.close()
    connection.close()


def fetch_expenses_for_date(expense_date):
    logger.info(f"fetch_expenses_for_date called with {expense_date}")
    with get_db_cursor() as cursor:
        cursor.execute("SELECT * FROM expenses WHERE DATE(expense_date) = %s", (expense_date,))
        expenses = cursor.fetchall()
        return expenses


def delete_expenses_for_date(expense_date):
    logger.info(f"delete_expenses_for_date called with {expense_date}")
    with get_db_cursor(commit=True) as cursor:
        cursor.execute("DELETE FROM expenses WHERE DATE(expense_date) = %s", (expense_date,))


def insert_expense(expense_date, amount, category, notes):
    logger.info(f"insert_expense called with date: {expense_date}, amount: {amount}, category: {category}, notes: {notes}")
    with get_db_cursor(commit=True) as cursor:
        cursor.execute(
            "INSERT INTO expenses (expense_date, amount, category, notes) VALUES (%s, %s, %s, %s)",
            (expense_date, amount, category, notes)
        )


def fetch_expense_summary(start_date, end_date):
    logger.info(f"fetch_expense_summary called with start: {start_date} end: {end_date}")
    with get_db_cursor() as cursor:
        cursor.execute(
            '''SELECT category, SUM(amount) as total 
               FROM expenses WHERE DATE(expense_date)
               BETWEEN %s and %s  
               GROUP BY category;''',
            (start_date, end_date)
        )
        data = cursor.fetchall()
        return data


def fetch_monthly_expense_summary(start_date, end_date):
    logger.info(f"fetch_monthly_expense_summary called with start: {start_date} end: {end_date}")
    
    with get_db_cursor() as cursor:
        cursor.execute(
            '''
            SELECT 
                DATE_FORMAT(expense_date, '%b') AS month,
                DATE_FORMAT(expense_date, '%Y-%m') AS month_sort,
                SUM(amount) as total
            FROM expenses
            WHERE DATE(expense_date) BETWEEN %s AND %s
            GROUP BY month_sort
            ORDER BY month_sort;
            ''',
            (start_date, end_date)
        )

        data = cursor.fetchall()

        # Convert to dictionary format (same style as category analytics)
        result = {}
        for row in data:
            result[row["month"]] = {
                "amount": float(row["total"])
            }

        return result



def set_budget(category, month, budget_amount):
    logger.info(
        f"set_budget called with category={category}, month={month}, budget={budget_amount}"
    )

    with get_db_cursor(commit=True) as cursor:

        # Check existing budget
        cursor.execute(
            '''
            SELECT id
            FROM budgets
            WHERE category=%s AND month=%s
            ''',
            (category, month)
        )

        existing = cursor.fetchone()

        # Update existing budget
        if existing:
            cursor.execute(
                '''
                UPDATE budgets
                SET budget_amount=%s
                WHERE category=%s AND month=%s
                ''',
                (budget_amount, category, month)
            )

        # Insert new budget
        else:
            cursor.execute(
                '''
                INSERT INTO budgets(category, month, budget_amount)
                VALUES(%s, %s, %s)
                ''',
                (category, month, budget_amount)
            )



def fetch_budget_vs_actual(month):
    logger.info(f"fetch_budget_vs_actual called with month={month}")

    with get_db_cursor() as cursor:

        cursor.execute(
        '''
        SELECT 
            COALESCE(e.category, b.category) AS category,
            COALESCE(b.budget_amount, 0) AS budget_amount,
            COALESCE(SUM(e.amount), 0) AS spent

        FROM budgets b
        LEFT JOIN expenses e
            ON e.category = b.category
            AND DATE_FORMAT(e.expense_date, '%Y-%m') =
                DATE_FORMAT(b.month, '%Y-%m')

        WHERE DATE_FORMAT(b.month, '%Y-%m') =
            DATE_FORMAT(%s, '%Y-%m')

        GROUP BY b.category, b.budget_amount

        UNION

        SELECT 
            e.category,
            0 AS budget_amount,
            SUM(e.amount) AS spent
        FROM expenses e
        WHERE DATE_FORMAT(e.expense_date, '%Y-%m') =
            DATE_FORMAT(%s, '%Y-%m')
        AND e.category NOT IN (SELECT category FROM budgets)
        GROUP BY e.category
        ''',
        (month, month)
    )

    data = cursor.fetchall()

    return data


if __name__ == "__main__":
    expenses = fetch_expenses_for_date("2024-09-30")
    print(expenses)
    # delete_expenses_for_date("2024-08-25")
    summary = fetch_expense_summary("2024-08-01", "2024-08-05")
    for record in summary:
        print(record)
