# WhatsApp-Based Food Ordering System

A full-stack application built with FastAPI, ReactJS, and SQLite that allows users to place food orders, while managing them through a dashboard and sending mock WhatsApp updates.

## Features

- **Store Dashboard**: Create, Update, Delete menu items.
- **Order Management**: View incoming orders, track statuses.
- **WhatsApp Notification Service**: Automatically generates simulated WhatsApp messages for order confirmations, stage updates, and cancellations.
- **Auto-generated documentation** & APIs with FastAPI.

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, SQLite, Pytest
- **Frontend**: ReactJS (Vite), TailwindCSS, Axios
- **SDK Generation**: OpenAPI Generator CLI

## Quick Setup

### 1. Execute Setup Script
In `powershell`, from the project root, run:
```powershell
.\setup.ps1
```
*(This sets up the Python virtual env and runs npm install for the React app).*

### 2. Run the Application
```powershell
.\run.ps1
```
This triggers two new windows:
- **Backend API**: `http://localhost:8000` (Docs at `/docs`)
- **Frontend Dashboard**: `http://localhost:5173`

> **Note**: This setup uses a Mock WhatsApp service. Text output of the "messages" can be found in `backend/whatsapp_mock_log.txt` once an order is placed!

## Running Unit Tests

To verify backend functionalities:
```powershell
cd backend
.\venv\Scripts\Activate.ps1
pytest app/tests/
```

## SDK Generation

Ensure that the backend server is running, then execute:
```powershell
.\generate_sdk.ps1
```
This will create a `whatsapp_food_sdk` folder containing fully generated Python bindings calling the local API.
