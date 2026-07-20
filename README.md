# FreelanceHub - Django & MongoDB Freelance Marketplace

FreelanceHub is a web-based freelance marketplace platform built with Django and MongoDB. It allows **Clients** to post projects, **Freelancers** to place bids, and **Admins** to monitor platform metrics and run reports. 

A unique feature of the project is its **dual-mode database backend**: it connects to a local MongoDB database by default, but seamlessly falls back to a clean in-memory mock MongoDB data structure if the local database server is not running, allowing the platform to run offline or without any database configuration.

---

## 📖 Table of Contents
1. [Project Overview & Key Features](#-project-overview--key-features)
2. [Languages & Technologies Used](#-languages--technologies-used)
3. [Software & Hardware Requirements](#-software--hardware-requirements)
4. [Project Directory Structure](#-project-directory-structure)
5. [How to Run the Application on Your Browser](#-how-to-run-the-application-on-your-browser)
6. [How to Access and Check the Database via Terminal](#-how-to-access-and-check-the-database-via-terminal)
7. [Database Schema & Collections](#-database-schema--collections)

---

## 🌟 Project Overview & Key Features

The system supports three user roles, each with its own workspace/panel:

*   **Client Panel**:
    *   Post new projects specifying title, description, budget, deadline, and required skills.
    *   View proposals (bids) submitted by freelancers.
    *   Accept bids to hire a freelancer and assign them to the project.
    *   Define milestones (title, amount) and release payments to freelancers once work is completed.
*   **Freelancer Panel**:
    *   Browse available/pending projects in the marketplace.
    *   Submit bids with custom pricing and proposal letters.
    *   View and manage active projects.
    *   Request completion of project milestones.
    *   Track earnings and payment history.
*   **Admin Hub**:
    *   Dashboard showcasing real-time platform statistics (total users, total bids, ongoing projects, completed milestones, total platform transaction volume, and platform revenue).
    *   View platform reports.
*   **Database Fallback Engine**:
    *   Connects to a running MongoDB database.
    *   If MongoDB is unreachable, it outputs a warning and activates an in-memory mock database wrapper (`core/db.py`) to run the project without data loss during local tests.

---

## 🛠️ Languages & Technologies Used

The project is built using standard modern web languages and web application frameworks:

| Language/Technology | Version | Usage in Project |
| :--- | :--- | :--- |
| **Python** | `3.14.0` (Supports `3.10+`) | Core backend coding, Django views, database connections, sessions management, and seeding scripts. |
| **Django** | `5.0.x` / `6.0.x` | Web framework handling routing, session middleware, templates rendering, and static file configuration. |
| **PyMongo** | `>=4.6, <5.0` | Driver library used to query MongoDB collections directly from Python. |
| **HTML5** | Standard | Structuring frontend pages and layout templates using Django template language. |
| **CSS3** | Standard | Custom styling located in `static/css/style.css` (using variables, grids, and flexboxes). |
| **JavaScript** | ES6+ | Client-side validation and dynamic dismissible alerts. |
| **MongoDB Query Language** | Standard | Used to manage and perform CRUD queries on the database. |

---

## 🖥️ Software & Hardware Requirements

### 💾 Software Requirements
*   **Operating System**: Windows 10/11, macOS, or Linux.
*   **Python**: Python `3.10` or higher installed.
*   **Database**: MongoDB Community Edition (v5.0, v6.0, or v7.0+) (Recommended, but optional due to fallback mode).
*   **Web Browser**: Google Chrome, Mozilla Firefox, Microsoft Edge, or Safari.
*   **Terminal/Shell**: Command Prompt, PowerShell, or Bash.
*   **Code Editor**: Visual Studio Code, Cursor, or Gemini IDE (Antigravity).

### ⚙️ Hardware Requirements (Minimum)
*   **CPU**: Intel Core i3 / AMD Ryzen 3 (or equivalent dual-core processor).
*   **RAM**: 4 GB RAM (8 GB or more recommended to run Django and MongoDB servers concurrently).
*   **Storage**: 500 MB of free hard drive space (for source code, packages, and database logs).

---

## 📁 Project Directory Structure

```text
python case study/
│
├── FreelanceHub/            # Main project configuration folder
│   ├── settings.py          # Django settings (databases, middleware, apps config)
│   ├── urls.py              # Main URL routing configuration
│   ├── wsgi.py / asgi.py    # Deployment servers interfaces
│   └── __init__.py
│
├── core/                    # Core web application directory
│   ├── db.py                # MongoDB connection handler & Mock fallback engine
│   ├── urls.py              # App-specific URL patterns (client, freelancer, admin)
│   ├── views.py             # View functions (business logic, DB queries, auth)
│   ├── apps.py / models.py  # Standard Django app files
│   └── migrations/          # Database migrations folder (for SQLite default tables)
│
├── static/                  # Static assets
│   └── css/
│       └── style.css        # Main stylesheet
│
├── templates/               # HTML template structure
│   ├── client/              # Pages for the Client role
│   ├── freelancer/          # Pages for the Freelancer role
│   ├── admin_hub/           # Pages for the Admin dashboard
│   ├── index.html           # Landing homepage
│   ├── login.html           # Login screen
│   └── register.html        # Registration screen
│
├── venv/                    # Python virtual environment folder
├── db.sqlite3               # Default SQLite database (primarily Django internal meta)
├── populate_db.py           # Seeding script to populate sample collections
├── requirements.txt         # Project package dependencies
└── README.md                # Documentation guide (this file)
```

---

## 🚀 How to Run the Application on Your Browser

### Step 1: Open Your Terminal
Open PowerShell or Command Prompt on Windows, or Terminal on macOS/Linux, and navigate to the project directory:
```bash
cd "c:\Users\lenovo\Desktop\video processing\python case study"
```

### Step 2: Activate the Virtual Environment
Activate the pre-configured virtual environment `venv`:
*   **Windows (PowerShell)**:
    ```powershell
    .\venv\Scripts\Activate.ps1
    ```
*   **Windows (Command Prompt / CMD)**:
    ```cmd
    .\venv\Scripts\activate.bat
    ```
*   **macOS / Linux**:
    ```bash
    source venv/bin/activate
    ```

### Step 3: Install Required Dependencies
Ensure you have Django and PyMongo installed by running:
```bash
pip install -r requirements.txt
```

### Step 4: Start Your MongoDB Server
Make sure your MongoDB server is running locally on port `27017`.
*(Note: If MongoDB is not installed or running, the application will display a warning and fall back to using an in-memory mock database).*

### Step 5: Seed the Database
Seed the MongoDB database `freelancehub_db` with test users, projects, and bids by running:
```bash
python populate_db.py
```
This script creates three default login credentials for testing:
*   **Client Account**: `client@acme.com` (Password: `client123`)
*   **Freelancer Account**: `freelancer@dev.com` (Password: `freelancer123`)
*   **Admin Account**: `admin@hub.com` (Password: `admin123`)

### Step 6: Start the Django Server
Run the local development server:
```bash
python manage.py runserver
```

### Step 7: Open the Application in a Web Browser
Open your browser and navigate to:
```text
http://127.0.0.1:8000/
```
From here, you can register new accounts or log in with the seeded accounts listed above.

---

## 💻 How to Access and Check the Database via Terminal

You can query and inspect the database through the terminal using either the **MongoDB Shell** or **Django Interactive Console**.

### Option A: Using the MongoDB Shell (`mongosh`)
If you have MongoDB CLI tools installed:
1. Open a new terminal window.
2. Enter the MongoDB interactive shell:
   ```bash
   mongosh
   ```
3. Connect to the project's database:
   ```javascript
   use freelancehub_db
   ```
4. View all database collections:
   ```javascript
   show collections
   ```
5. View documents within the collections:
   *   **View Registered Users**:
       ```javascript
       db.users.find().pretty()
       ```
   *   **View Projects**:
       ```javascript
       db.projects.find().pretty()
       ```
   *   **View Bids/Proposals**:
       ```javascript
       db.bids.find().pretty()
       ```
   *   **View Project Milestones**:
       ```javascript
       db.milestones.find().pretty()
       ```
   *   **View Payments**:
       ```javascript
       db.payments.find().pretty()
       ```

---

### Option B: Using the Django Shell (Python Terminal)
If you don't have MongoDB shell installed, or you are running in Mock/Fallback mode, you can inspect the data directly using Python from the Django shell:

1. Open your terminal inside the active project directory with the virtual environment activated.
2. Launch the Django interactive python shell:
   ```bash
   python manage.py shell
   ```
3. Run the following Python code to query the database:
   ```python
   # Import the database resolver
   from core.db import get_db

   # Get database instance (resolves to MongoDB or In-Memory Mock)
   db = get_db()

   # Check the total number of users
   users_count = db.users.count_documents({})
   print(f"Total Users: {users_count}")

   # Find and display all users
   print("--- Registered Users List ---")
   for user in db.users.find():
       print(f"Name: {user.get('name')}, Email: {user.get('email')}, Role: {user.get('role')}")

   # Find and display all projects
   print("\n--- Active Projects List ---")
   for project in db.projects.find():
       print(f"Title: {project.get('title')}, Budget: \u20b9{project.get('budget')}, Status: {project.get('status')}")
   ```
4. Exit the Python terminal:
   ```python
   exit()
   ```

---

## 🗄️ Database Schema & Collections

Here is the structured schema design for the MongoDB collections used inside `freelancehub_db`:

### 1. `users` Collection
Stores credential details of all registerable accounts.
```json
{
  "_id": "ObjectId",
  "name": "String",
  "email": "String (lowercase, unique)",
  "role": "String (Client / Freelancer / Admin)",
  "password": "String (SHA-256 Hashed)",
  "created_at": "String (YYYY-MM-DD HH:MM:SS)"
}
```

### 2. `projects` Collection
Contains projects posted by clients.
```json
{
  "_id": "ObjectId",
  "title": "String",
  "description": "String",
  "budget": "Integer (Total allocated budget)",
  "deadline": "String (YYYY-MM-DD)",
  "skills_list": ["Array of Strings"],
  "client_id": "String (Reference ID to users)",
  "client_name": "String",
  "status": "String (Pending / Active / Completed)",
  "freelancer_id": "String or null",
  "freelancer_name": "String or null",
  "created_at": "String (YYYY-MM-DD HH:MM:SS)"
}
```

### 3. `bids` Collection
Stores proposal details submitted by freelancers for pending projects.
```json
{
  "_id": "ObjectId",
  "project_id": "String (Reference ID to projects)",
  "project_title": "String",
  "client_id": "String",
  "client_name": "String",
  "freelancer_id": "String",
  "freelancer_name": "String",
  "amount": "Integer (Bidded Price)",
  "proposal": "String (Proposal Pitch)",
  "status": "String (Pending / Accepted / Withdrawn)",
  "created_at": "String (YYYY-MM-DD HH:MM:SS)"
}
```

### 4. `milestones` Collection
Tracks progress increments for active projects.
```json
{
  "_id": "ObjectId",
  "project_id": "String (Reference ID to projects)",
  "title": "String",
  "amount": "Integer (Budget allocated for this milestone)",
  "status": "String (Pending / Completed)",
  "payment_status": "String (Pending / Released)",
  "created_at": "String (YYYY-MM-DD HH:MM:SS)"
}
```

### 5. `payments` Collection
Logs billing transactions for completed and released milestones.
```json
{
  "_id": "ObjectId",
  "milestone_id": "String (Reference ID to milestones)",
  "milestone_title": "String",
  "project_id": "String",
  "amount": "Integer",
  "payment_status": "String (Released)",
  "date": "String (YYYY-MM-DD HH:MM:SS)"
}
```
