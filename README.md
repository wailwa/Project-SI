# London Student Living

An incremental Django web application for managing student accommodation workflows. The project is under development.

## Local setup

Run these commands in PowerShell from the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/accounts/login/`. Student self-registration is available at `/accounts/register/`. The admin site is at `/admin/`.

The login page uses email and password. Public registration only creates student accounts; staff accounts should be provisioned by an administrator and assigned the appropriate role. Keep the development database and credentials local. Do not use the Django development server or development secret key for deployment.

## Current account pages

- Sign in, student registration and sign out.
- Personal shortcuts with create/edit/remove actions.
- In-app notification list and mark-as-read actions.
- Admin management for accounts and audit records.

These pages are temporary, plain HTML scaffolding for early workflow checks and will be refined as the project UI is designed.
