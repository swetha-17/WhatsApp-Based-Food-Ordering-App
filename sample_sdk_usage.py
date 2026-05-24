"""
sample_sdk_usage.py
Demonstrates using the whatsapp_food_sdk to interact with the Food Ordering API.

Prerequisites:
  1. Backend must be running: run.ps1
  2. SDK must be generated: python generate_sdk_python.py
"""
import sys

try:
    from whatsapp_food_sdk import FoodOrderingClient
except ImportError:
    print("Error: SDK not found. Run: python generate_sdk_python.py")
    sys.exit(1)

def main():
    print("=" * 55)
    print("  WhatsApp Food Ordering SDK - Sample Usage Script")
    print("=" * 55)

    # Initialize the client
    client = FoodOrderingClient(base_url="http://localhost:8000")

    # 1. Add a menu item
    print("\n[1] Adding a new menu item via SDK...")
    item = client.menu.add_menu_item(
        name="SDK Burger",
        price=12.99,
        description="A burger added via the Python SDK",
        is_available=True
    )
    print(f"    Created: #{item['id']} - {item['name']} @ ${item['price']}")

    # 2. List all menu items
    print("\n[2] Listing all menu items...")
    items = client.menu.list_menu_items()
    for m in items:
        status = "Available" if m['is_available'] else "Unavailable"
        print(f"    #{m['id']} {m['name']} - ${m['price']} [{status}]")

    # 3. Place an order
    print("\n[3] Placing a food order...")
    order = client.orders.place_order(
        customer_name="SDK Test Customer",
        whatsapp_number="+919876543210",
        items=[{"menu_item_id": item['id'], "quantity": 2}]
    )
    print(f"    Order Created: #{order['id']} | Status: {order['status']} | Total: ${order['total_price']}")
    print(f"    (WhatsApp confirmation would be sent to {order['whatsapp_number']})")

    # 4. Get order by ID
    print(f"\n[4] Retrieving order #{order['id']} by ID...")
    retrieved = client.orders.get_order_by_id(order['id'])
    print(f"    Customer: {retrieved['customer_name']} | Items: {len(retrieved['items'])}")

    # 5. List all orders
    print("\n[5] Listing all orders...")
    orders = client.orders.list_orders()
    for o in orders:
        print(f"    #{o['id']} - {o['customer_name']} | {o['status']} | ${o['total_price']}")

    # 6. Update order status
    print(f"\n[6] Updating order #{order['id']} status to 'preparing'...")
    updated = client.orders.update_order_status(order['id'], "preparing")
    print(f"    Order #{updated['id']} is now: '{updated['status']}'")
    print(f"    (WhatsApp status update sent to customer)")

    print("\n" + "=" * 55)
    print("  Sample SDK execution complete! All APIs working.")
    print("=" * 55)

if __name__ == "__main__":
    main()
