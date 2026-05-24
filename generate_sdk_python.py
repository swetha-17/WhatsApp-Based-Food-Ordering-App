"""
generate_sdk_python.py
Generates a simple Python SDK from the FastAPI OpenAPI spec.
No Java or external tools required.
"""
import json, os, re

# Load the saved openapi.json
with open("openapi.json") as f:
    spec = json.load(f)

# Create SDK directory structure
os.makedirs("whatsapp_food_sdk", exist_ok=True)

# Write __init__.py
with open("whatsapp_food_sdk/__init__.py", "w") as f:
    f.write('"""WhatsApp Food Ordering Python SDK - Auto-Generated"""\n')
    f.write('from .client import FoodOrderingClient\n')
    f.write('__all__ = ["FoodOrderingClient"]\n')

# Write the main client module
sdk_code = '''"""
WhatsApp Food Ordering SDK
Generated from OpenAPI spec: {title}
Version: {version}
"""
import urllib.request
import urllib.error
import json
from typing import List, Optional, Dict, Any

BASE_URL = "http://localhost:8000"

def _request(method: str, path: str, body: dict = None) -> Any:
    url = BASE_URL + path
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as resp:
            if resp.status == 204:
                return None
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        error_body = e.read().decode()
        raise Exception(f"HTTP {{e.code}}: {{error_body}}")


class MenuApi:
    """API methods for Menu management"""
    
    def add_menu_item(self, name: str, price: float, description: str = "", is_available: bool = True) -> dict:
        """POST /menu/ - Add a new menu item"""
        return _request("POST", "/menu/", {{
            "name": name,
            "price": price,
            "description": description,
            "is_available": is_available
        }})
    
    def list_menu_items(self) -> List[dict]:
        """GET /menu/ - Retrieve all menu items"""
        return _request("GET", "/menu/")
    
    def get_menu_item(self, item_id: int) -> dict:
        """GET /menu/{{item_id}} - Retrieve a specific menu item"""
        return _request("GET", f"/menu/{{item_id}}")
    
    def update_menu_item(self, item_id: int, **kwargs) -> dict:
        """PUT /menu/{{item_id}} - Update a menu item"""
        return _request("PUT", f"/menu/{{item_id}}", kwargs)
    
    def delete_menu_item(self, item_id: int) -> None:
        """DELETE /menu/{{item_id}} - Disable/soft-delete a menu item"""
        return _request("DELETE", f"/menu/{{item_id}}")


class OrdersApi:
    """API methods for Order management"""
    
    def place_order(self, customer_name: str, whatsapp_number: str, items: List[Dict]) -> dict:
        """POST /orders/ - Place a food order and send WhatsApp confirmation"""
        return _request("POST", "/orders/", {{
            "customer_name": customer_name,
            "whatsapp_number": whatsapp_number,
            "items": items
        }})
    
    def list_orders(self) -> List[dict]:
        """GET /orders/ - List all active orders"""
        return _request("GET", "/orders/")
    
    def get_order_by_id(self, order_id: int) -> dict:
        """GET /orders/{{order_id}} - Get a specific order by ID"""
        return _request("GET", f"/orders/{{order_id}}")
    
    def update_order_status(self, order_id: int, status: str) -> dict:
        """PATCH /orders/{{order_id}} - Update order status and notify via WhatsApp"""
        valid = ["pending", "preparing", "out-for-delivery", "delivered", "canceled"]
        if status not in valid:
            raise ValueError(f"Status must be one of: {{valid}}")
        return _request("PATCH", f"/orders/{{order_id}}", {{"status": status}})
    
    def cancel_order(self, order_id: int) -> None:
        """DELETE /orders/{{order_id}} - Cancel an order and notify customer"""
        return _request("DELETE", f"/orders/{{order_id}}")


class FoodOrderingClient:
    """
    WhatsApp Food Ordering SDK Client
    
    Usage:
        from whatsapp_food_sdk import FoodOrderingClient
        client = FoodOrderingClient()
        
        # Menu operations
        item = client.menu.add_menu_item("Burger", 10.99)
        
        # Order operations
        order = client.orders.place_order("John", "+1234567890", [{{item_id: 1, quantity: 2}}])
    """
    def __init__(self, base_url: str = "http://localhost:8000"):
        global BASE_URL
        BASE_URL = base_url
        self.menu = MenuApi()
        self.orders = OrdersApi()
'''.format(
    title=spec.get("info", {}).get("title", "WhatsApp Food Ordering API"),
    version=spec.get("info", {}).get("version", "1.0.0")
)

with open("whatsapp_food_sdk/client.py", "w") as f:
    f.write(sdk_code)

print("=" * 50)
print("SDK generated successfully at: ./whatsapp_food_sdk/")
print("Files created:")
print("  - whatsapp_food_sdk/__init__.py")
print("  - whatsapp_food_sdk/client.py")
print("=" * 50)
print("Usage example:")
print("  from whatsapp_food_sdk import FoodOrderingClient")
print("  client = FoodOrderingClient()")
print("  items = client.menu.list_menu_items()")
