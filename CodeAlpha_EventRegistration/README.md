# CodeAlpha_EventRegistration

Backend Task 2 for the CodeAlpha Backend Development internship: an Event Registration System built with Django, Django REST Framework and SQLite.

## Features
- Models: `Event` and `Registration` (links a user to an event; unique per user + event)
- Token authentication (signup / login)
- Public endpoints to list events and view event details
- Logged-in users can register, view their registrations, and cancel them
- Capacity checks (no registering for full or past events) and duplicate-registration protection
- Admin panel for organizers at `/admin/`

## Setup (Windows / VS Code terminal)
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations events
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000/admin/, log in, and add some events (use a future date).
Run the tests with `python manage.py test`.

## API
| Method | URL | Auth | Purpose |
|---|---|---|---|
| POST | `/api/auth/signup/` | no | create account, returns token |
| POST | `/api/auth/login/` | no | username + password -> token |
| GET | `/api/events/` | no | list events |
| GET | `/api/events/<id>/` | no | event details |
| POST | `/api/events/<id>/register/` | yes | register for an event |
| GET | `/api/registrations/` | yes | my registrations |
| GET | `/api/registrations/<id>/` | yes | one of my registrations |
| DELETE | `/api/registrations/<id>/` | yes | cancel my registration |

Send the token as the header `Authorization: Token <key>`.

## Try it in PowerShell
```powershell
$r = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/auth/signup/ `
     -ContentType "application/json" -Body '{"username":"alice","password":"S3cure-pass!42"}'
$h = @{ Authorization = "Token $($r.token)" }

Invoke-RestMethod http://127.0.0.1:8000/api/events/
Invoke-RestMethod -Method Post -Headers $h http://127.0.0.1:8000/api/events/1/register/
Invoke-RestMethod -Headers $h http://127.0.0.1:8000/api/registrations/
Invoke-RestMethod -Method Delete -Headers $h http://127.0.0.1:8000/api/registrations/1/
```
(Or use the Thunder Client / Postman extension in VS Code.)

## Using PostgreSQL instead of SQLite
`pip install psycopg2-binary`, then replace `DATABASES` in `eventreg/settings.py`:
```python
DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": "eventreg", "USER": "postgres", "PASSWORD": "...", "HOST": "localhost", "PORT": "5432",
}}
```
