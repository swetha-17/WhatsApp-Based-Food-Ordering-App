from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime

# Menu Item Schemas
class MenuItemBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    is_available: bool = True

class MenuItemCreate(MenuItemBase):
    pass

class MenuItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    is_available: Optional[bool] = None

class MenuItem(MenuItemBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

# Order Item Schemas
class OrderItemCreate(BaseModel):
    menu_item_id: int
    quantity: int

class OrderItem(BaseModel):
    id: int
    menu_item_id: int
    quantity: int
    menu_item: MenuItem
    model_config = ConfigDict(from_attributes=True)

# Order Schemas
class OrderBase(BaseModel):
    customer_name: str
    whatsapp_number: str

class OrderCreate(OrderBase):
    items: List[OrderItemCreate]

class OrderStatusUpdate(BaseModel):
    status: str

class Order(OrderBase):
    id: int
    status: str
    total_price: float
    created_at: datetime
    items: List[OrderItem]
    model_config = ConfigDict(from_attributes=True)
