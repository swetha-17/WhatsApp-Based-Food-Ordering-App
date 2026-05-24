from fastapi import APIRouter, Depends, HTTPException, Form, Response
from sqlalchemy.orm import Session
from typing import List
import re

from ..database import get_db
from ..models import models
from ..schemas import schemas
from ..services.whatsapp_service import whatsapp_service

router = APIRouter(
    prefix="/orders",
    tags=["orders"],
)

@router.post("/", response_model=schemas.Order, status_code=201)
def create_order(order: schemas.OrderCreate, db: Session = Depends(get_db)):
    total_price = 0.0
    
    # Validate items and calculate total price
    for item in order.items:
        menu_item = db.query(models.MenuItem).filter(models.MenuItem.id == item.menu_item_id).first()
        if not menu_item:
            raise HTTPException(status_code=404, detail=f"Menu item {item.menu_item_id} not found")
        if not menu_item.is_available:
            raise HTTPException(status_code=400, detail=f"Menu item {item.menu_item_id} is currently unavailable")
        
        total_price += menu_item.price * item.quantity

    # Create the order
    db_order = models.Order(
        customer_name=order.customer_name,
        whatsapp_number=order.whatsapp_number,
        total_price=total_price,
        status="pending"
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)

    # Add items
    for item in order.items:
        db_order_item = models.OrderItem(
            order_id=db_order.id,
            menu_item_id=item.menu_item_id,
            quantity=item.quantity
        )
        db.add(db_order_item)
        
    db.commit()
    db.refresh(db_order)
    
    # Send WhatsApp confirmation
    whatsapp_service.send_order_confirmation(
        order_id=db_order.id,
        to_number=db_order.whatsapp_number,
        customer_name=db_order.customer_name,
        total_price=db_order.total_price
    )

    return db_order

@router.get("/", response_model=List[schemas.Order])
def read_orders(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    orders = db.query(models.Order).offset(skip).limit(limit).all()
    return orders

@router.get("/{order_id}", response_model=schemas.Order)
def read_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.patch("/{order_id}", response_model=schemas.Order)
def update_order_status(order_id: int, status_update: schemas.OrderStatusUpdate, db: Session = Depends(get_db)):
    db_order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if db_order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    
    valid_statuses = ["pending", "preparing", "out-for-delivery", "delivered", "canceled"]
    if status_update.status not in valid_statuses:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    db_order.status = status_update.status
    db.commit()
    db.refresh(db_order)
    
    # WhatsApp notification
    whatsapp_service.send_status_update(
        order_id=db_order.id,
        to_number=db_order.whatsapp_number,
        customer_name=db_order.customer_name,
        status=db_order.status
    )
    
    return db_order

@router.delete("/{order_id}", status_code=204)
def cancel_order(order_id: int, db: Session = Depends(get_db)):
    db_order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if db_order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    
    db_order.status = "canceled"
    db.commit()
    
    # WhatsApp cancellation notification
    whatsapp_service.send_cancellation_message(
        order_id=db_order.id,
        to_number=db_order.whatsapp_number,
        customer_name=db_order.customer_name
    )
    
    return None

@router.post("/incoming")
def receive_incoming_whatsapp(
    From: str = Form(...),
    Body: str = Form(...),
    ProfileName: str = Form(None),
    db: Session = Depends(get_db)
):
    body_text = Body.strip().lower()

    if body_text in ["hi", "hello", "hey", "menu", "list"]:
        # Query database for all available menu items
        menu_items = db.query(models.MenuItem).filter(models.MenuItem.is_available == True).all()
        if not menu_items:
            reply_text = (
                "Welcome to the WhatsApp Food Court! 🍔🍕\n\n"
                "Our kitchen is currently closed. No menu items are available right now."
            )
        else:
            reply_text = "Welcome to the WhatsApp Food Court! 🍔🍕\n\nHere is our Menu:\n"
            for item in menu_items:
                reply_text += f"\n👉 [{item.id}] *{item.name}* - ${item.price:.2f}\n   _{item.description}_\n"
            reply_text += (
                "\nTo place an order, reply with:\n"
                "*Order <item_id> <quantity>*\n"
                "(Example: `Order 1 2` to order two burgers)\n"
                "\nTo track your order status, reply with:\n"
                "*Status <order_id>*\n"
                "(Example: `Status 5`)"
            )

    elif body_text.startswith("order"):
        # Regex parse: order <item_id> <quantity>
        match = re.search(r"order\s+(\d+)(?:\s+(\d+))?", body_text)
        if not match:
            reply_text = (
                "⚠️ Invalid order format. To place an order, send:\n"
                "*Order <item_id> <quantity>*\n"
                "(Example: `Order 1 2`)"
            )
        else:
            item_id = int(match.group(1))
            quantity = int(match.group(2)) if match.group(2) else 1
            
            # Look up menu item
            menu_item = db.query(models.MenuItem).filter(models.MenuItem.id == item_id).first()
            if not menu_item:
                reply_text = f"❌ Menu item #{item_id} not found. Reply with *Menu* to see available options."
            elif not menu_item.is_available:
                reply_text = f"❌ *{menu_item.name}* is currently sold out! Reply with *Menu* to choose something else."
            else:
                customer_whatsapp = From.replace("whatsapp:", "").strip()
                customer_name = ProfileName if ProfileName else "WhatsApp Customer"
                
                # Create Order
                total_price = menu_item.price * quantity
                db_order = models.Order(
                    customer_name=customer_name,
                    whatsapp_number=customer_whatsapp,
                    total_price=total_price,
                    status="pending"
                )
                db.add(db_order)
                db.commit()
                db.refresh(db_order)
                
                # Add Order Item
                db_order_item = models.OrderItem(
                    order_id=db_order.id,
                    menu_item_id=menu_item.id,
                    quantity=quantity
                )
                db.add(db_order_item)
                db.commit()
                db.refresh(db_order)
                
                reply_text = (
                    f"🎉 *Order Placed Successfully!*\n\n"
                    f"Order ID: *#{db_order.id}*\n"
                    f"Item: {quantity}x *{menu_item.name}*\n"
                    f"Total Price: *${total_price:.2f}*\n\n"
                    f"Your order is now being queued. We will notify you here when the kitchen starts preparing it!"
                )

    elif body_text.startswith("status"):
        match = re.search(r"status\s+(\d+)", body_text)
        if not match:
            reply_text = "⚠️ Invalid status format. Send:\n*Status <order_id>*\n(Example: `Status 5`)"
        else:
            order_id = int(match.group(1))
            customer_whatsapp = From.replace("whatsapp:", "").strip()
            
            db_order = db.query(models.Order).filter(models.Order.id == order_id).first()
            if not db_order:
                reply_text = f"❌ Order #{order_id} not found."
            elif db_order.whatsapp_number != customer_whatsapp:
                reply_text = f"❌ Order #{order_id} does not belong to your phone number."
            else:
                status_emojis = {
                    "pending": "⏳ Pending",
                    "preparing": "👨‍🍳 Preparing",
                    "out-for-delivery": "🛵 Out for Delivery",
                    "delivered": "✅ Delivered",
                    "canceled": "❌ Canceled"
                }
                status_text = status_emojis.get(db_order.status, db_order.status)
                reply_text = (
                    f"📦 *Order Status Update*\n\n"
                    f"Order ID: *#{db_order.id}*\n"
                    f"Status: *{status_text}*\n"
                    f"Total: *${db_order.total_price:.2f}*"
                )

    elif body_text.startswith("cancel"):
        match = re.search(r"cancel\s+(\d+)", body_text)
        if not match:
            reply_text = "⚠️ Invalid cancel format. Send:\n*Cancel <order_id>*\n(Example: `Cancel 5`)"
        else:
            order_id = int(match.group(1))
            customer_whatsapp = From.replace("whatsapp:", "").strip()
            
            db_order = db.query(models.Order).filter(models.Order.id == order_id).first()
            if not db_order:
                reply_text = f"❌ Order #{order_id} not found."
            elif db_order.whatsapp_number != customer_whatsapp:
                reply_text = f"❌ Order #{order_id} does not belong to your phone number."
            elif db_order.status in ["delivered", "canceled"]:
                reply_text = f"❌ Order #{order_id} cannot be canceled because it is already {db_order.status}."
            else:
                db_order.status = "canceled"
                db.commit()
                reply_text = f"✅ *Order Canceled Successfully!*\n\nYour Order #{order_id} has been canceled. We hope to serve you again soon!"

    else:
        reply_text = (
            f"👋 Hello! I am your WhatsApp Food Ordering Bot.\n\n"
            f"Here are the keywords you can send:\n"
            f"• *Menu* - View available items\n"
            f"• *Order <item_id> <qty>* - Place an order\n"
            f"• *Status <order_id>* - Track your order\n"
            f"• *Cancel <order_id>* - Cancel an active order\n\n"
            f"Reply with *Menu* to start ordering! 🍔🍕"
        )

    xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>{reply_text}</Message>
</Response>"""
    
    return Response(content=xml_content, media_type="application/xml")
