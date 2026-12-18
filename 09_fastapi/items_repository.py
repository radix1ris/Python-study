from psycopg.rows import dict_row
from db_connection import connect_psycopg

def get_all_items_db():
    with connect_psycopg() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("SELECT * FROM items")
            result = cursor.fetchall()
            return result