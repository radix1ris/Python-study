from fastapi import FastAPI
from fastapi import HTTPException
from pydantic import BaseModel,Field,ConfigDict
import sqlite3
app = FastAPI()
DB_PATH = "items.db"
class Item_Model(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name:str = Field(min_length=1)
    stock:int = Field(ge=0)

class Response_Model(BaseModel):
    id:int
    name:str
    stock:int

class Update_Stock(BaseModel):
    stock:int = Field(ge=0)

def connect_sql():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    return connection,cursor

@app.get("/items/{item_id}",response_model=Response_Model)
def get_item(item_id:int):
    connection,cursor=connect_sql()
    try:
        cursor.execute("""
        SELECT*FROM items
        WHERE id=?
        """,(item_id,))
        result=cursor.fetchone()
    except sqlite3.Error:
        raise HTTPException(
            status_code=500,
            detail = "データベース処理に失敗しました"
        )
    finally:
        connection.close()
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="アイテムが見つかりませんでした"
        )
    return dict(result)

@app.post("/items",status_code=201)
def post_item(item_model:Item_Model):
    connection,cursor=connect_sql()
    try:
        cursor.execute("""
        INSERT INTO items(name,stock)
        VALUES(?,?)
        """,(item_model.name,item_model.stock))
        item_id = cursor.lastrowid
        connection.commit()
    except sqlite3.Error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="データベース処理に失敗しました"
        )
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
    return {"message":"アイテムを追加しました","id":item_id}

@app.get("/items",response_model=list[Response_Model])
def all_get_items():
    connection,cursor=connect_sql()
    try:
        cursor.execute("""
        SELECT*FROM items
        """)
        items_deta = cursor.fetchall()
    except sqlite3.Error:
        raise HTTPException(
            status_code=500,
            detail="データベース処理に失敗しました"
        )
    finally:
        connection.close()
    result = [dict(item_deta)for item_deta in items_deta]
    return result

@app.patch("/items/{item_id}")
def update_item(item_id:int,update_deta:Update_Stock):
    connection,cursor=connect_sql()
    try:
        cursor.execute("""
        UPDATE items
        SET stock = ?
        WHERE id = ?
        """,(update_deta.stock,item_id))
        result = cursor.rowcount
        connection.commit()
    except sqlite3.Error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="データベース処理に失敗しました"
        )
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
    if result == 0:
        raise HTTPException(
            status_code=404,
            detail="アイテムが見つかりませんでした"
        )
    return {"message":"在庫数を変更しました"}

@app.delete("/items/{item_id}")
def delete_item(item_id:int):
    connection,cursor=connect_sql()
    try:
        cursor.execute("""
        DELETE FROM items
        WHERE id = ?
        """,(item_id,))
        result = cursor.rowcount
        connection.commit()
    except sqlite3.Error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="データベース処理に失敗しました"
        )
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
    if result == 0:
        raise HTTPException(
            status_code=404,
            detail="アイテムが見つかりませんでした"
        )
    return {"message":"指定したアイテムを削除しました"}






