from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import menu, orders

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="WhatsApp Food Ordering API",
    description="API for managing food orders with WhatsApp notifications.",
    version="1.0.0",
)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(menu.router)
app.include_router(orders.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the WhatsApp Food Ordering API. Please check /docs for documentation."}
