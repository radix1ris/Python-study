from fastapi import FastAPI,HTTPException
import psycopg
from dotenv import load_dotenv
import os
from pydantic import BaseModel,Field,ConfigDict
from psycopg.rows import dict_row
app = FastAPI()
load_dotenv()
password = os.getenv("DB_PASSWORD")

class Item_Model(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name:str = Field(min_length=1)
    stock:int = Field(ge=0)

class Update_Model(BaseModel):
    stock:int = Field(ge=0)

class Item_Response(BaseModel):
    id:int
    name:str
    stock:int

def connect_psycopg():
    return psycopg.connect(
        host = "localhost",
        port = 5432,
        dbname = "inventry",
        user = "postgres",
        password = password
    )

def connect_test_psycopg():
    return psycopg.connect(
        host = "localhost",
        port = 5432,
        dbname = "inventory_test",
        user = "postgres",
        password = password
    )
    
@app.get("/items",response_model=list[Item_Response])
def all_get_items():
    try:
        with connect_psycopg() as connection:
            with connection.cursor(row_factory=dict_row) as cursor:
                cursor.execute("SELECT * FROM items")
                result = cursor.fetchall()
    except psycopg.Error:
        raise HTTPException(
            status_code = 500,
            detail = "データベース処理に失敗しました"
        )
    return result
            
@app.post("/items",response_model=Item_Response)
def post_item(item_model:Item_Model):
    try:
        with connect_psycopg() as connection:
            with connection.cursor(row_factory=dict_row) as cursor:
                cursor.execute("INSERT INTO items(name,stock) VALUES(%s,%s)RETURNING id,name,stock",(item_model.name,item_model.stock))
                result = cursor.fetchone()
    except psycopg.Error:
        raise HTTPException(
            status_code=500,
            detail="データベース処理に失敗しました"
        )
    return result
          
@app.put("/items/{item_id}",response_model=Item_Response)
def put_item(item_model:Item_Model,item_id:int):
    try:
        with connect_psycopg() as connection:
            with connection.cursor(row_factory=dict_row) as cursor:
                cursor.execute("UPDATE items SET name = %s,stock = %s WHERE id = %s RETURNING id,name,stock",(item_model.name,item_model.stock,item_id))
                result = cursor.fetchone()
                if result is None:
                    raise HTTPException(
                        status_code = 404,
                        detail = "商品が見つかりませんでした"
                    )
    except psycopg.Error:
        raise HTTPException(
            status_code = 500,
            detail = "データベース処理に失敗しました"
        )
    return result

@app.patch("/items/{item_id}",response_model = Item_Response)
def patch_item(item_id:int,update_model:Update_Model):
    try:
        with connect_psycopg() as connection:
            with connection.cursor(row_factory=dict_row) as cursor:
                cursor.execute("UPDATE items SET stock = %s WHERE id = %s RETURNING id,name,stock",(update_model.stock,item_id))
                result = cursor.fetchone()
                if result is None:
                    raise HTTPException(
                        status_code = 404,
                        detail = "商品が見つかりませんでした"
                    )
    except psycopg.Error:
        raise HTTPException(
            status_code = 500,
            detail = "データベース処理に失敗しました"
        )
    return result

@app.delete("/items/{item_id}")
def delete_item(item_id:int):
    try:
        with connect_psycopg() as connection:
            with connection.cursor(row_factory=dict_row) as cursor:
                cursor.execute("DELETE FROM items WHERE id = %s",(item_id,))
                result = cursor.rowcount
                if result == 0:
                    raise HTTPException(
                        status_code = 404,
                        detail = "商品が見つかりませんでした"
                    )
    except psycopg.Error:
        raise HTTPException(
            status_code = 500,
            detail = "データベース処理に失敗しました"
        )
    return {"message":"指定した商品を削除しました"}








