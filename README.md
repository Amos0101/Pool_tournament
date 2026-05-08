# CueEvents — Pool Tournament Manager

A focused Django web app for managing pool/billiards events and tournaments.

## Setup

```bash
# 1. Clone / extract the project
cd pool_tournament

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run migrations
python manage.py migrate

# 5. Create admin user
python manage.py createsuperuser

# 6. Run the server
python manage.py runserver
```

Visit http://127.0.0.1:8000

## Admin Login (dev only)
- URL: http://127.0.0.1:8000/admin/
- Username: admin | Password: admin123

## Features
- Post events with poster upload
- Player self-registration
- Admin confirms/manages registrations
- Group stage generation (automatic)
- Schedule matches & enter results
- Standings auto-update after each result
- Group Stage + Knockout support
