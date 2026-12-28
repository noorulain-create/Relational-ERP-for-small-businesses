# DigLedger – ERP Management System

**DigLedger** is a web-based Enterprise Resource Planning (ERP) system developed to simplify and centralize business operations for small businesses.

The system brings together customer management, inventory, sales, purchasing, and reporting in one platform.

## 🚀 Features

- **User Authentication:** Secure login and role-based access control.
- **Customer Management:** Add, view, update, and manage customer records.
- **Inventory Management:** Manage products, stock quantities, and reorder levels.
- **Sales Management:** Create sales transactions and manage payments.
- **Purchasing Management:** Manage suppliers and purchase orders.
- **Stock Tracking:** Record inventory changes and monitor stock movements.
- **Reports:** View business information and generate reports.
- **Role Management:** Different access permissions for Admin, Manager, Sales Staff, and Store Keeper.

## 🛠️ Technologies Used

- **Backend:** Python, Django
- **Database:** MySQL
- **Frontend:** HTML, CSS, Bootstrap, JavaScript
- **Charts:** Chart.js
- **PDF Generation:** ReportLab
- **Excel Export:** openpyxl

## 👥 User Roles

| Role | Responsibility |
|---|---|
| Admin | Overall system and user management |
| Manager | Manage business operations and reports |
| Sales Staff | Handle customers and sales |
| Store Keeper | Manage inventory and purchasing |

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd DigLedger
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows:**

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the database

- Install and start MySQL.
- Create a database for DigLedger.
- Configure the database credentials in Django's `settings.py` or your environment configuration.

### 6. Apply migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Create an administrator account

```bash
python manage.py createsuperuser
```

### 8. Run the development server

```bash
python manage.py runserver
```

Open your browser and visit:

```text
http://127.0.0.1:8000/
```

## 🎯 Project Objective

The main objective of DigLedger is to reduce manual business processes, improve inventory accuracy, simplify sales and purchasing operations, and provide centralized access to business information.

## 👩‍💻 Project Information

- **Project Name:** DigLedger
- **Project Type:** ERP Web Application
- **Development Framework:** Django
- **Database:** MySQL
- **Project Team:** Two Members
- **Purpose:** Academic Software Engineering Project

---

**DigLedger – Simplifying Business Management Through Technology.**
