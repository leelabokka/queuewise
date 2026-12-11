# QueueWise – Appointment and Queue Management System

A beginner-friendly full-stack starter based on the supplied QueueWise specification.

## Stack
- Backend: Python, Django, Django REST Framework, SQLite
- Authentication: JWT (SimpleJWT)
- Frontend: React, Vite
- CORS: django-cors-headers

## Requirements
- Python 3.10+
- Node.js 18+
- npm

## Run the backend (Windows PowerShell)
```powershell
cd backend
py -m venv env
.\env\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
py manage.py makemigrations
py manage.py migrate
py manage.py seed_services
py manage.py runserver 8000
```

Create a staff user from the backend terminal:
```powershell
py manage.py createsuperuser
```
Then use Django admin to change that user's `user_type` to `staff` and set `counter_name`.

## Run the frontend (second terminal)
```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```
Open http://localhost:3000

## Main API endpoints
- `GET /api/services/` – paginated service list; supports search, category, department, mode, rating, ordering, page_size
- `GET /api/services/<id>/` – service detail
- `GET /api/services/<id>/availability/?date=YYYY-MM-DD` – eight daily slots
- `POST /api/users/register/` – create citizen account
- `POST /api/token/` – obtain JWT access and refresh tokens
- `GET /api/users/profile/` – current user's profile
- `GET, POST /api/bookings/` – list or create own bookings
- `GET /api/bookings/<id>/` – booking details with live queue position
- `POST /api/bookings/<id>/cancel/` – cancel a booking that has not been called
- `GET /api/counter/queue/?date=YYYY-MM-DD` – staff counter queue
- `POST /api/counter/bookings/<id>/advance/` – advance queue status
- `POST /api/counter/bookings/<id>/no-show/` – mark no-show

## Important project rules
- The server enforces permissions; frontend route hiding is not security.
- Slots are supplied by the backend (09:00, 10:00, 11:00, 12:00, 14:00, 15:00, 16:00, 17:00).
- Booking creation uses a database transaction and a row lock to protect slot capacity.
- A full slot returns HTTP 409 Conflict.
- Queue position is calculated when requested; it is not stored.
- Cancelled bookings free capacity; no-shows do not.
- Public service lists are paginated and return a `results` array.
