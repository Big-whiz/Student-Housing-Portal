
# 🏫 Student Hostel Allocation & Waitlist System

A full-stack, automated student housing portal built with **Django**, **PostgreSQL**, **Redis/Celery**, and **React**. This system ensures fair, priority-based room distribution and uses database-level concurrency protections to prevent race-condition overbookings during high-traffic periods.

## 🌟 Key Features

* **Concurrency-Safe Bookings:** Uses `select_for_update()` and atomic transactions to guarantee that two students cannot book the exact same bed at the exact same millisecond.
* **Automated Priority Waitlist:** A custom scoring algorithm ranks students on the waitlist based on disability status, academic level, and application date instead of a simple First-Come-First-Serve (FCFS) queue.
* **Background Task Processing:** A Celery worker, backed by Redis, runs asynchronously to process the waitlist, automatically reserving rooms for the highest-priority students when space opens up.
* **Premium React SPA:** A dynamic, beautiful Glassmorphism frontend built with Vite that connects to the backend REST APIs.
* **Admin Dashboard:** A robust Django Admin panel featuring automated bed-occupancy calculations, local image uploads (`ImageField`), and waitlist management.
* **REST API:** Fully featured endpoints using Django REST Framework for Room Listings, Allocation creation, and Waitlist registration.

## 🛠️ Tech Stack

* **Backend:** Python, Django, Django REST Framework
* **Database:** PostgreSQL (Transactions & Concurrency), Redis (Message Broker)
* **Background Jobs:** Celery (Asynchronous task queues)
* **Frontend:** React, Vite, Vanilla CSS (Glassmorphism UI)

## 🚀 Getting Started (Local Development)

### 1. Prerequisites
* Python 3.10+
* Node.js & npm
* PostgreSQL
* Redis Server (running on `localhost:6379`)

### 2. Backend Setup (`/hostel_allocation`)

1. Clone the repository and navigate into the folder.
2. Create and activate a Virtual Environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```
3. Install dependencies:
   ```bash
   pip install django djangorestframework psycopg2-binary celery redis Pillow django-cors-headers
   ```
4. **Configure Database & Secrets:** Open `hostel_allocation/settings.py` and replace `<YOUR_DJANGO_SECRET_KEY_HERE>` with a secure Django secret. Replace `<YOUR_DB_PASSWORD_HERE>` with your PostgreSQL password. 
5. Create your PostgreSQL database:
   ```sql
   CREATE DATABASE hostel_db;
   ```
6. Run migrations:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
7. Create a superuser for the Admin panel:
   ```bash
   python manage.py createsuperuser
   ```
8. Start the development server:
   ```bash
   python manage.py runserver
   ```
*(Optional) Start the Celery Worker:*
```bash
celery -A hostel_allocation worker -l info --pool=solo
```

### 3. Frontend Setup (`/frontend`)

1. Open a new terminal and navigate to the `/frontend` directory.
2. Install npm packages:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```

### 4. Admin Setup
Visit `http://localhost:8000/admin/` to create Hostels, Rooms, and Students. When creating a Hostel, you can optionally upload a local image file. The React frontend (`http://localhost:5173/` or `http://localhost:5174/`) will dynamically consume this data.

## 🧪 Testing
The backend features robust database testing to ensure that race conditions cannot bypass capacity limits.
```bash
python manage.py test allocations
```
