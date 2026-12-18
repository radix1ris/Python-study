from psycopg.rows import dict_row
from db_connection import connect_psycopg

def get_all_items_db():
    with connect_psycopg() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("SELECT * FROM items")
            result = cursor.fetchall()
            return result

def post_item_db(name,stock):
    with connect_psycopg() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("INSERT INTO items(name,stock)VALUES(%s,%s)RETURNING id,name,stock",(name,stock))
            result = cursor.fetchone()
            return result

def put_item_db(item_id,name,stock):
    with connect_psycopg() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("UPDATE items SET name = %s,stock = %s WHERE id = %s RETURNING id,name,stock",(name,stock,item_id))
            result = cursor.fetchone()
            return result

def patch_item_db(item_id,stock):
    with connect_psycopg() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("UPDATE items SET stock = %s WHERE id = %s RETURNING id,name,stock",(stock,item_id))
            result = cursor.fetchone()
            return result

def delete_item_db(item_id):
    with connect_psycopg() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("DELETE FROM items WHERE id = %s",(item_id,))
            result = cursor.rowcount
            return result