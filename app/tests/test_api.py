from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ..main import app
from ..database import Base, get_db
import pytest
import re

# Test DB URL
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_food_ordering.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def run_around_tests():
    # Setup - drop and recreate tables before each test for isolation
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    # Teardown
    Base.metadata.drop_all(bind=engine)

def test_create_menu_item():
    response = client.post(
        "/menu/",
        json={"name": "Burger", "description": "Beef burger", "price": 10.50}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Burger"
    assert data["price"] == 10.50
    assert data["is_available"] == True
    assert "id" in data

def test_read_menu_items():
    client.post("/menu/", json={"name": "Burger", "price": 10.50})
    response = client.get("/menu/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Burger"

def test_create_order():
    # Setup test menu item
    menu_resp = client.post("/menu/", json={"name": "Pizza", "price": 15.00})
    menu_item_id = menu_resp.json()["id"]

    response = client.post(
        "/orders/",
        json={
            "customer_name": "Test User",
            "whatsapp_number": "+1234567890",
            "items": [{"menu_item_id": menu_item_id, "quantity": 2}]
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["customer_name"] == "Test User"
    assert data["total_price"] == 30.00
    assert data["status"] == "pending"

def test_update_order_status():
    menu_resp = client.post("/menu/", json={"name": "Pizza", "price": 15.00})
    order_resp = client.post(
        "/orders/",
        json={
            "customer_name": "Test User",
            "whatsapp_number": "+1234567890",
            "items": [{"menu_item_id": menu_resp.json()["id"], "quantity": 1}]
        }
    )
    order_id = order_resp.json()["id"]

    response = client.patch(f"/orders/{order_id}", json={"status": "preparing"})
    assert response.status_code == 200
    assert response.json()["status"] == "preparing"

def test_cancel_order():
    menu_resp = client.post("/menu/", json={"name": "Pizza", "price": 15.00})
    order_resp = client.post(
        "/orders/",
        json={
            "customer_name": "Test User",
            "whatsapp_number": "+1234567890",
            "items": [{"menu_item_id": menu_resp.json()["id"], "quantity": 1}]
        }
    )
    order_id = order_resp.json()["id"]

    response = client.delete(f"/orders/{order_id}")
    assert response.status_code == 204

    # Verify status changed
    check_resp = client.get(f"/orders/{order_id}")
    assert check_resp.json()["status"] == "canceled"

def test_incoming_whatsapp_menu():
    # 1. Add menu item
    client.post("/menu/", json={"name": "Chatbot Burger", "price": 10.00})
    
    # 2. Call incoming webhook with "menu" command
    response = client.post(
        "/orders/incoming",
        data={"From": "whatsapp:+916369565685", "Body": "menu"}
    )
    assert response.status_code == 200
    assert "application/xml" in response.headers["content-type"]
    xml_content = response.text
    assert "<Response>" in xml_content
    assert "Chatbot Burger" in xml_content

def test_incoming_whatsapp_order():
    # 1. Add menu item
    menu_resp = client.post("/menu/", json={"name": "Chatbot Pizza", "price": 12.00})
    menu_item_id = menu_resp.json()["id"]
    
    # 2. Call incoming webhook to place order
    response = client.post(
        "/orders/incoming",
        data={"From": "whatsapp:+916369565685", "Body": f"order {menu_item_id} 3", "ProfileName": "Swetha"}
    )
    assert response.status_code == 200
    xml_content = response.text
    assert "Order Placed Successfully" in xml_content
    assert "Chatbot Pizza" in xml_content
    assert "$36.00" in xml_content
    
    # 3. Call incoming webhook to check status
    order_id_match = re.search(r"Order ID: \*#(\d+)\*", xml_content)
    if order_id_match:
        order_id_num = order_id_match.group(1)
        status_resp = client.post(
            "/orders/incoming",
            data={"From": "whatsapp:+916369565685", "Body": f"status {order_id_num}"}
        )
        assert status_resp.status_code == 200
        assert "Pending" in status_resp.text

        # 4. Call incoming webhook to cancel order
        cancel_resp = client.post(
            "/orders/incoming",
            data={"From": "whatsapp:+916369565685", "Body": f"cancel {order_id_num}"}
        )
        assert cancel_resp.status_code == 200
        assert "Canceled Successfully" in cancel_resp.text
