import items_postgres_api
import items_repository
from items_postgres_api import app
from fastapi.testclient import TestClient
from dotenv import load_dotenv
import pytest
import os
import psycopg
load_dotenv()
password = os.getenv("DB_PASSWORD")
client = TestClient(app)
def connect_test_psycopg():
    return psycopg.connect(
        host = "localhost",
        port = 5432,
        dbname = "inventory_test",
        user = "postgres",
        password = password
    )
@pytest.fixture
def monkeypatch_connect(monkeypatch):
    monkeypatch.setattr(
            items_postgres_api,
            "connect_psycopg",
            connect_test_psycopg
        )

    monkeypatch.setattr(
        items_repository,
        "connect_psycopg",
        connect_test_psycopg
    )

@pytest.fixture
def created_item_id(monkeypatch_connect):
    with connect_test_psycopg() as connection:
        with connection.cursor() as cursor:
            cursor.execute("INSERT INTO items(name,stock) VALUES(%s,%s)RETURNING id",("ぶどう",40))
            item_id = cursor.fetchone()[0]
    yield item_id
    with connect_test_psycopg() as connection:
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM items WHERE id = %s",(item_id,))

@pytest.fixture
def nonexistent_item_id(monkeypatch_connect):
    with connect_test_psycopg() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT MAX(id) FROM items")
                max_id = cursor.fetchone()
    if max_id[0] is None:
        item_id = 0
    else:
        item_id = max_id[0] + 1
    return item_id

def test_connect(monkeypatch_connect):
    with items_postgres_api.connect_psycopg() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database();")
            result = cursor.fetchone()
    assert result[0] == "inventory_test"
    assert items_postgres_api.connect_psycopg is connect_test_psycopg

def test_get(created_item_id):
    found = False
    get_response = client.get("/items")
    assert get_response.status_code == 200
    for item in get_response.json():
        if item["id"] == created_item_id:
            found = True
            assert item["name"] == "ぶどう"
            assert item["stock"] == 40
            break
    assert found

def test_post(monkeypatch_connect):
    item_id = None
    try:
        post_response = client.post(
            "/items",
            json = {"name":"りんご","stock":10}
        )
        assert post_response.status_code == 200
        item_id = post_response.json()["id"]
        assert post_response.json()["name"] == "りんご"
        assert post_response.json()["stock"] == 10
        with connect_test_psycopg() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM items WHERE id = %s",(item_id,))
                item_data = cursor.fetchone()
                assert item_data is not None
                assert item_data[1] == "りんご"
                assert item_data[2] == 10
    finally:
        if item_id is not None:
            with connect_test_psycopg() as connection:
                with connection.cursor() as cursor:
                    cursor.execute("DELETE FROM items WHERE id = %s",(item_id,))

def test_put(created_item_id):
    put_response = client.put(
        f"/items/{created_item_id}",
        json = {"name":"りんご","stock":30}
    )
    assert put_response.status_code == 200
    assert put_response.json()["id"] == created_item_id
    item_id = put_response.json()["id"]
    assert put_response.json()["name"] == "りんご"
    assert put_response.json()["stock"] == 30
    with connect_test_psycopg() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM items WHERE id = %s",(item_id,))
            item_data = cursor.fetchone()
            assert item_data is not None
            assert item_data[1] == "りんご"
            assert item_data[2] == 30

def test_patch(created_item_id):
    patch_response = client.patch(
        f"/items/{created_item_id}",
        json = {"stock":50}
    )
    assert patch_response.status_code == 200
    assert patch_response.json()["id"] == created_item_id
    item_id = patch_response.json()["id"]
    assert patch_response.json()["name"] == "ぶどう"
    assert patch_response.json()["stock"] == 50
    with connect_test_psycopg() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM items WHERE id = %s",(item_id,))
            item_data = cursor.fetchone()
            assert item_data is not None
            assert item_data[1] == "ぶどう"
            assert item_data[2] == 50
            
def test_delete(created_item_id):
    item_id = created_item_id
    delete_response = client.delete(f"/items/{item_id}")
    assert delete_response.status_code == 200
    more_delete_response = client.delete(f"/items/{item_id}")
    assert more_delete_response.status_code == 404
    with connect_test_psycopg() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM items WHERE id = %s",(item_id,))
            item_data = cursor.fetchone()
            assert item_data is None
    
def test_put_404(nonexistent_item_id):
    item_id = nonexistent_item_id
    put_response = client.put(
        f"/items/{item_id}",
        json = {"name":"りんご","stock":20}
    )
    assert put_response.status_code == 404
    
def test_patch_404(nonexistent_item_id):
    item_id = nonexistent_item_id
    patch_response = client.patch(
    f"/items/{item_id}",
        json = {"stock":50}
    )
    assert patch_response.status_code == 404

def test_delete_404(nonexistent_item_id):
    item_id = nonexistent_item_id
    delete_response = client.delete(f"/items/{item_id}")
    assert delete_response.status_code == 404

def test_patch_422(monkeypatch_connect):
    patch_response = client.patch(
        "/items/99999",
        json = {"stock":-50}
    )
    assert patch_response.status_code == 422
    assert patch_response.json()["detail"][0]["loc"] == ["body","stock"]
    assert patch_response.json()["detail"][0]["type"] == "greater_than_equal"

def test_put_422(monkeypatch_connect):
    put_response = client.put(
        "/items/99999",
        json = {"name":"","stock":20}
        )
    assert put_response.status_code == 422
    assert put_response.json()["detail"][0]["loc"] == ["body","name"]
    assert put_response.json()["detail"][0]["type"] == "string_too_short"

