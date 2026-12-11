from fastapi.testclient import TestClient
from items_postgres_api import app 
client = TestClient(app)

def test_post_item_name():
    response = client.post(
        "/items",
        json = {"name":"","stock":10}
    )
    assert response.json()["detail"][0]["type"]== "string_too_short"
    assert response.json()["detail"][0]["loc"]== ["body","name"] 
    assert response.status_code == 422

def test_post_item_stock():
    response = client.post(
        "/items",
        json = {"name":"みかん","stock":-20}
    )
    assert response.json()["detail"][0]["type"] == "greater_than_equal"
    assert response.json()["detail"][0]["loc"] == ["body","stock"]
    assert response.status_code == 422