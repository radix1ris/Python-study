from fastapi.testclient import TestClient
import sqlite3
from items_api import app
import items_api
import pytest
client = TestClient(app)

@pytest.fixture
def use_test_db(monkeypatch,tmp_path):
    test_path = tmp_path/"test_items.db"
    monkeypatch.setattr(items_api,"DB_PATH",test_path)
    connection = sqlite3.connect(test_path)
    cursor = connection.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS items(
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        stock INTEGER NOT NULL
    )
    """)
    connection.commit()
    connection.close()

def test_negative_stock(use_test_db):
    response = client.post(
        "/items",
        json = {"name":"ノート","stock":-10}
    )
    assert response.status_code==422

def test_empty_name(use_test_db):
    response = client.post(
        "/items",
        json = {"name":"   ","stock":10}
    )
    assert response.status_code == 422

def test_item_not_found(use_test_db):
    response = client.get(
        "/items/99999"
    )
    assert response.status_code==404
    assert response.json()["detail"] == "アイテムが見つかりませんでした"

def test_delete_not_found(use_test_db):
    response = client.delete(
        "/items/99999",
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "アイテムが見つかりませんでした"

def test_create_item(use_test_db):
    response = client.post(
        "/items",
        json={"name":"えんぴつ","stock":50}
    )
    assert response.status_code==201
    item_id = response.json()["id"]
    get_response = client.get(
        f"/items/{item_id}",
    )
    assert get_response.json()["name"] == "えんぴつ"
    assert get_response.json()["stock"] == 50
    assert get_response.status_code == 200


def test_update_item(use_test_db):
    post_response = client.post(
        "/items",
        json = {"name":"えんぴつ","stock":50}
    )
    item_id = post_response.json()["id"]
    patch_response = client.patch(
        f"/items/{item_id}",
        json={"stock":30}
    )
    assert patch_response.status_code == 200
    get_response = client.get(
        f"/items/{item_id}"
    )
    assert get_response.json()["stock"] == 30

def test_delete_item(use_test_db):
    post_response = client.post(
        "/items",
        json = {"name":"えんぴつ","stock":60}
    )
    item_id = post_response.json()["id"]
    delete_response = client.delete(
        f"/items/{item_id}"
    )
    assert delete_response.status_code == 200
    get_response = client.get(
        f"/items/{item_id}"
    )
    assert get_response.status_code == 404

def test_negative_update_stock(use_test_db):
    post_response = client.post(
        "/items",
        json = {"name":"えんぴつ","stock":60}
    )
    item_id = post_response.json()["id"]
    assert post_response.status_code == 201
    patch_response = client.patch(
        f"/items/{item_id}",
        json = {"stock":-10}
    )
    assert patch_response.status_code == 422
    get_response = client.get(
        f"/items/{item_id}"
    )
    assert get_response.status_code == 200
    assert get_response.json()["stock"] == 60

def test_patch_not_found(use_test_db):
    patch_response = client.patch(
        "/items/99999",
        json={"stock":30}
    )
    assert patch_response.status_code == 404

