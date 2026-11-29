# CraveCart – Online Food Ordering System

> **College Mini-Project**: A single-restaurant online food ordering web application built with Python Flask, SQLite, and vanilla frontend technologies.

---

## 🍽️ Features & Overview

- **Customer Operations**:
  - Discover artisanal categories and seasonal dishes.
  - Interactive search and category filters.
  - Session-based cart with dynamic quantity adjustments.
  - Cash on Delivery (COD) checkout with delivery details.
  - Real-time visual order tracking through progressive statuses.
- **Administrator Portal**:
  - Secure role-based administrative control panel.
  - Operational metrics and revenue insights.
  - Menu catalog management (Create, Read, Update, Delete) with image uploads.
  - Instant stock availability toggle (In Stock / Out of Stock).
  - Customer order fulfillment and status transitions.

---

## 🛠️ Technology Stack

| Layer | Component | Notes |
| :--- | :--- | :--- |
| **Backend** | Python 3.9+ / Flask 3.x | Application Factory Pattern with Modular Blueprints |
| **Database** | SQLite 3 | Relational file-based database (`instance/cravecart.db`) |
| **ORM** | Flask-SQLAlchemy 3.x | Declarative ORM models with `Decimal` precision |
| **Authentication**| Flask-Login 0.6+ & Werkzeug | Password hashing (PBKDF2-SHA256) & session management |
| **Forms & CSRF** | Flask-WTF 1.2+ & WTForms | Server-side validation and CSRF token protection |
| **Frontend** | HTML5, CSS3, Vanilla JS (ES6+) | Warm Cream, Deep Green, and Terracotta design system |

---

## 📁 Project Structure

```text
Online food ordering system/
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore rules
├── README.md                 # Project documentation
├── PROJECT_SPEC.md           # Full technical specifications & ERD
├── IMPLEMENTATION_LOG.md     # Progress tracker across all phases
├── requirements.txt          # Python dependencies
├── config.py                 # Multi-environment configurations (Dev, Test, Prod)
├── run.py                    # Application launch entrypoint
├── instance/
│   └── cravecart.db          # SQLite database storage
├── app/
│   ├── __init__.py           # Application factory (create_app)
│   ├── extensions.py         # SQLAlchemy, LoginManager, CSRFProtect instances
│   ├── models.py             # Database models (User, Category, FoodItem, Order, OrderItem)
│   ├── commands.py           # CLI commands (init-db, seed-db, create-admin)
│   ├── auth/                 # Authentication blueprint (/auth)
│   ├── customer/             # Customer catalog blueprint (/, /menu)
│   ├── admin/                # Admin control blueprint (/admin)
│   ├── services/             # Business logic & cart calculations
│   ├── static/
│   │   ├── css/main.css      # Design system variables, responsive styles
│   │   ├── js/main.js        # Vanilla client behaviors & flash dismissals
│   │   └── images/           # Placeholder graphics & upload targets
│   └── templates/
│       ├── base.html         # Master layout
│       ├── auth/             # Login & registration views
│       ├── customer/         # Catalog & landing page views
│       ├── admin/            # Admin dashboard views
│       └── errors/           # Custom error pages (403, 404, 500)
└── tests/
    ├── conftest.py           # Pytest test fixtures
    ├── test_models.py        # Model & relationship verification
    └── test_cli_and_routes.py# CLI & route smoke tests
```

---

## 🚀 Setup & Installation Instructions

### 1. Prerequisites
- Python 3.9 or higher
- pip (Python package installer)

### 2. Clone / Open the Project
```bash
cd "Online food ordering system"
```

### 3. Create and Activate Virtual Environment
```bash
python3 -m venv venv

# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

### 6. Initialize & Seed Database
```bash
# Initialize database tables
flask init-db

# Seed demonstration categories and food items
flask seed-db

# Create an administrator account interactively (secure prompt)
flask create-admin
```

### 7. Run the Development Server
```bash
python run.py
```
Open your browser and navigate to:
**`http://127.0.0.1:5000`**

---

## 🧪 Running Automated Tests

Run the complete test suite with `pytest`:
```bash
pytest -v
```

---

## 🌐 Configuration & Deployment (Render & PostgreSQL)

CraveCart is configured with separate, dedicated environments for **Development**, **Testing**, and **Production**.

### 1. Development Configuration
- **Database**: Local SQLite stored at `instance/cravecart.db`.
- **Debug Mode**: `DEBUG = True` with live reloading.
- **Cookies**: Standard cookies over HTTP (`SESSION_COOKIE_SECURE = False`, `SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = 'Lax'`).
- **Secret Key**: Loaded from `.env`, with a safe fallback for local developers.

### 2. Production Configuration
- **Database**: PostgreSQL hosted on Render (accessed via `DATABASE_URL`).
- **Driver**: `psycopg2-binary` (compatible with modern SQLAlchemy).
- **Debug Mode**: Strictly disabled (`DEBUG = False`, `TESTING = False`).
- **HTTPS & Cookie Security**: Enforces HTTPS-only cookies (`SESSION_COOKIE_SECURE = True`), JavaScript-inaccessible tokens (`SESSION_COOKIE_HTTPONLY = True`), and `SameSite='Lax'`.
- **Zero Insecure Defaults**: The application safely refuses to start if `SECRET_KEY` or `DATABASE_URL` is missing.

### 3. Required Render Environment Variables
Configure the following environment variables in your Render Web Service dashboard under **Environment**:

| Variable | Value / Description | Example |
| :--- | :--- | :--- |
| `FLASK_ENV` | Explicit environment selector | `production` |
| `SECRET_KEY` | 64-character cryptographic random string | Run `python -c "import secrets; print(secrets.token_hex(32))"` |
| `DATABASE_URL` | Render PostgreSQL internal connection string | `postgres://user:pass@dpg-...-a.oregon-postgres.render.com/cravecart` |
| `PYTHON_VERSION`| Target Python runtime version | `3.9.6` (or `3.10` / `3.11`) |

### 4. PostgreSQL Connection & Dialect Normalization
Render provides PostgreSQL connection strings with the legacy `postgres://` prefix. Modern SQLAlchemy strictly expects `postgresql://` and defaults to psycopg 3 if the driver is unspecified. 

CraveCart includes automatic database URL normalization (`normalize_database_url` in `config.py`), seamlessly translating `postgres://` and unqualified `postgresql://` into `postgresql+psycopg2://` so the installed `psycopg2` driver is explicitly utilized without manual intervention.

### 5. Render Build & Start Commands
- **Build Command**:
  ```bash
  pip install -r requirements.txt
  ```
- **Start Command**:
  ```bash
  gunicorn run:app
  ```

### 6. Database Initialization on Render
In production, database tables are **not** created automatically on web worker startup (preventing race conditions across multi-worker deployments). 

After deploying your web service and PostgreSQL database on Render:
1. Open the **Render Shell** tab for your web service.
2. Initialize database tables and seed demo dishes:
   ```bash
   flask init-db
   flask seed-db
   flask create-admin
   ```

---

## 🛡️ Security Highlights

1. **No Client-Side Price Reliance**: All cart line items and order totals are calculated directly on the server against active database prices.
2. **Password Encryption**: Uses salted PBKDF2-SHA256 password hashes; plaintext passwords are never stored.
3. **Role-Based Guards**: Administrative endpoints are protected via strict role authorization checks (`role == 'admin'`).
4. **CSRF Tokens**: All form mutations and AJAX calls are verified using CSRF protection.
5. **HTTPS Session Protection**: In production, all session cookies and remember-me tokens are restricted to HTTPS with SameSite=Lax and HttpOnly flags.
6. **Safe Production Failures**: No fallback secrets exist in production; missing environment variables halt startup safely without exposing credentials.
