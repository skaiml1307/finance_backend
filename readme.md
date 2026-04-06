# Finance Backend

A backend system built with **FastAPI** and **SQLite** for managing users, financial records, and analytics. It supports role-based access control (Admin, Analyst, Viewer) and provides endpoints for CRUD operations and financial summaries.


## Features
- **User Management**
  - Create, list, deactivate users (Admin only)
- **Financial Records**
  - Add, update, delete records (Admin/Analyst)
  - View records with filters (All roles)
- **Analytics**
  - Dashboard summary (income, expenses, net balance)
  - Category totals
  - Recent activity
  - Monthly trends


## Tech Stack
- FastAPI (web framework)
- SQLite (database)
- SQLAlchemy (ORM)
- Uvicorn (ASGI server)
- bcrypt (password hashing)


## Setup Instructions (I have worked on Windows)

1. **Clone the repository**
   ```powershell
   git clone <your-repo-url>
   cd finance_backend

2. **Create virtual environment**
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate

3. **Install dependencies**
   ```powershell
   pip install -r requirements.txt

4. **Run the server**
   ```powershell
   uvicorn main:app --reload
 
 5. **Access API docs**
    Swagger UI: http://127.0.0.1:8000/docs

## Roles
1. Admin → manage users, records, analytics
2. Analyst → manage records, view analytics
3. Viewer → read-only access to records and analytics

## API endpoints 
- POST /users/?role=admin - Create user
- GET /users/?role=admin - List users
- PUT /users/{id}/deactivate?role=admin - Deactivate user

## Financial Records
- POST /records/?role=analyst - Create record
- GET /records/?role=viewer - List records (filters: type, category, date range)
- PUT /records/{id}?role=admin - Update record
- DELETE /records/{id}?role=admin - Delete record

## Analytics
- GET /analytics/summary?role=viewer - Dashboard summary
- GET /analytics/category?role=viewer - Category totals
- GET /analytics/recent?role=viewer - Recent activity
- GET /analytics/trends?role=viewer - Monthly trends