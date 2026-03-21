# Student Portal: Project Overview Report

## 🎯 Purpose
The Student Portal is a full-stack educational web application designed to help students manage their academic journey. It provides a centralized dashboard where students can create accounts, view available courses, seamlessly handle their own enrollment, and track their recent grades.

## ⚙️ How It Works
The project uses a modern decoupled architecture consisting of a **Python API Backend** and a **React Frontend**.

1.  **Backend Services (`app/`)**: 
    - The backend acts as the brain of the operation. It handles the business logic (authenticating users, creating enrollments, fetching grades) and directly communicates with the database.
    - Information is stored securely using an Object-Relational Mapper (ORM), protecting against SQL injection while maintaining strict schemas for `Users`, `Courses`, `Enrollments`, and `Grades`.
    - It exposes JSON API endpoints (like `/api/login` and `/api/courses`) that the frontend can interact with.

2.  **Frontend Interface (`frontend/`)**:
    - The frontend acts as the visual client. Built as a Single Page Application (SPA), it sends HTTP requests to the backend endpoints and dynamically updates the browser view without requiring full page reloads.
    - *(Note: Currently, the frontend scaffolding is initialized using Vite, but the actual custom UI components are pending implementation).*

## 🛠️ Technologies Used
### Backend
- **Python / Flask**: The core web framework serving the API.
- **Flask-SQLAlchemy**: The ORM used for interacting with the database using Python objects.
- **Flask-Login**: Manages user sessions and protects private routes.
- **Werkzeug**: Used for secure, salted password hashing.
- **SQLite**: The lightweight default relational database (easily swappable to PostgreSQL or MySQL for production via the `DATABASE_URL` environment variable).

### Frontend
- **React 18**: The JavaScript library used to build the user interface components.
- **Vite**: A lightning-fast frontend build tool and local development server.

---

## 🚀 How to Run the Project Locally

To run the full stack, you need to spin up both the backend server and the frontend server simultaneously.

### Step 1: Start the Backend API
Open a PowerShell terminal inside your project root (`d:\student portal`).

```powershell
# 1. Activate the Python virtual environment
.\.venv\Scripts\Activate.ps1

# 2. Install required backend dependencies (if you haven't already)
python -m pip install -r requirements.txt
pip install flask-cors

# 3. (Optional) Seed the database with 4 sample courses so the catalog isn't empty!
$env:FLASK_APP="run.py"
flask seed

# 4. Start the Flask development server
python run.py
```
*The backend API will now be running at `http://127.0.0.1:5000`.*

### Step 2: Start the Frontend Application
Open a **new, separate** PowerShell terminal and navigate to the `frontend` folder (`d:\student portal\frontend`).

```powershell
# 1. Install Node.js dependencies
npm install

# 2. Start the Vite development server
npm run dev
```
*The React frontend will now be running, typically at `http://localhost:5173`.*

You can now navigate to the frontend URL in your browser to view the application.
