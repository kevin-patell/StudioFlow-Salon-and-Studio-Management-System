# StudioFlow — Salon Management System

A responsive, modern Django web application for managing a boutique hair, barber, beauty, and wellness salon. Built with **Python**, **Django 5**, **HTML5**, **CSS3**, **JavaScript**, and **Bootstrap 5**.

---

## Project Architecture

```text
StudioFlow/
├── manage.py
├── requirements.txt
├── .gitignore
├── .env                  # Local only (excluded from Git)
├── .env.example          # Safe placeholder template
├── README.md
│
├── StudioFlow/           # Core Django project configuration
│   ├── settings.py       # Env-driven config (SECRET_KEY, DEBUG, SALON_SETTINGS)
│   ├── urls.py           # Root URL routing + media serving + error handlers
│   ├── asgi.py
│   └── wsgi.py
│
├── apps/
│   ├── core/             # Home, About, Contact, ContactMessage model, seed_demo command
│   ├── accounts/         # Registration, Login, CSRF-safe POST Logout
│   ├── services/         # ServiceCategory, Service, listing/search/detail views
│   ├── staff/            # StaffMember profiles, media uploads, listing/detail views
│   ├── appointments/     # Appointment requests, pre-selected booking, my appointments
│   ├── customers/        # CustomerProfile (auto-created via signal) & profile editor
│   └── dashboard/        # Staff-protected custom management dashboard (never named `admin`)
│
├── templates/            # Reusable base layout, partials, public & dashboard pages
├── static/               # Custom CSS theme, vanilla JS, cohesive salon SVG imagery
└── media/staff/          # Uploaded staff photos (excluded from Git except .gitkeep)
```

---

## Key Features Implemented

- **Shared Responsive Layout (`base.html`)**: Reusable navbar, mobile collapse menu, user menu dropdown, Django messages banner, and footer powered by a single context processor (`SALON_SETTINGS`).
- **Home Page**: Editorial hero section, studio highlights bar, featured services cards, transparent pricing preview, team showcase, and hours/CTA banner.
- **About Page**: Editable studio introduction, live counts (active services, categories, staff), mission & vision, hygiene & quality pillars, and team preview.
- **Services**: Category filtering, keyword search, service cards with images/duration/pricing, detailed service pages with specialists and related offerings, and direct "Book This Service" pre-selection links.
- **Staff**: Profile cards with uploaded photos (plus clean fallback), roles, experience, specialization chips, full biography pages, and direct specialist booking links.
- **Contact**: Configurable studio address/phone/email/hours, configurable Google Maps embed (`SALON_MAP_EMBED_URL`), and a validated, database-backed contact form with CSRF protection.
- **Appointments**: Guest and authenticated appointment request workflow, dynamic service price/duration preview via JS, server-side date/time validation, unique reference codes (`SF-XXXXXX`), session/owner-scoped confirmation page, and customer booking history + cancellation.
- **Authentication & Customers**: User registration (with unique email validation), login with safe `next` redirect handling, POST-only logout, auto-created `CustomerProfile` via Django signals, and editable customer preferences.
- **Custom Dashboard (`/dashboard/`)**: Protected by `staff_required` (anonymous users redirect to login; non-staff users receive HTTP `403`). Manage appointment statuses, services, staff profiles (with image upload), customers, and contact inquiries.
- **Built-in Django Admin (`/admin/`)**: Unmodified and available only to authorized staff/superusers.

---

## Requirements

- **Python** 3.11+ (3.12 recommended)
- **Git**

---

## Local Setup Instructions (Windows PowerShell)

### 1. Create and Activate Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

*(On macOS/Linux: `python3 -m venv venv && source venv/bin/activate`)*

### 2. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` if not already present, and generate a strong `SECRET_KEY`:

```powershell
Copy-Item .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Paste the generated value into `SECRET_KEY=` inside `.env`. You can also customize `SALON_NAME`, `SALON_ADDRESS`, `SALON_PHONE`, `SALON_EMAIL`, hours, and `SALON_MAP_EMBED_URL` in `.env` without editing templates.

> **Security Note:** `.env` is ignored by `.gitignore`. Never commit `.env`, real secret keys, database passwords, or `*.sqlite3` files.

### 4. Apply Database Migrations

```powershell
python manage.py migrate
```

*(If you modify any models later, run `python manage.py makemigrations` followed by `python manage.py migrate`.)*

### 5. Load Optional Sample Salon Data

Populate realistic editable placeholder categories, services, and staff profiles:

```powershell
python manage.py seed_demo
```

### 6. Create a Superuser

```powershell
python manage.py createsuperuser
```

### 7. Run Checks & Automated Tests

```powershell
python manage.py check
python manage.py test
```

### 8. Start the Development Server

```powershell
python manage.py runserver
```

Visit:
- Public site: `http://127.0.0.1:8000/`
- Custom Dashboard (staff only): `http://127.0.0.1:8000/dashboard/`
- Django Admin (staff only): `http://127.0.0.1:8000/admin/`

---

## Manual Testing Checklist

### Functional Checks
- [ ] Home page (`/`) loads cleanly with hero, featured services, pricing preview, staff cards, and CTA banner.
- [ ] About page (`/about/`) renders mission, vision, hygiene standards, and active counts.
- [ ] Services page (`/services/`) lists categories, supports category filter and search.
- [ ] Service detail page (`/services/<slug>/`) loads the right service and links to booking with `?service=<slug>` pre-selected.
- [ ] Staff page (`/staff/`) displays team profiles and uploaded photos (or placeholder).
- [ ] Contact page (`/contact/`) rejects invalid inputs with clear validation errors and saves valid messages to the database.
- [ ] Appointment form (`/appointments/book/`) validates future dates, shows dynamic service preview, generates a unique reference code, and stores the booking.
- [ ] Registration (`/accounts/register/`), Login (`/accounts/login/`), and Logout work end-to-end.
- [ ] Navbar and footer links all resolve using named Django URL patterns (no 404s).
- [ ] Unknown route (e.g., `/nonexistent/`) returns HTTP `404`.

### Permission & Access Checks
- [ ] Public visitors can browse public pages and submit contact/appointment forms.
- [ ] Anonymous visitors opening `/dashboard/` are redirected to `/accounts/login/`.
- [ ] Logged-in non-staff customers opening `/dashboard/` receive HTTP `403`.
- [ ] Authorized staff/superuser accounts can access `/dashboard/` and `/admin/`.
- [ ] A guest cannot view another guest's appointment confirmation URL without the originating session.

### Responsive Checks
- [ ] Desktop (1440px), Laptop (1280px), Tablet (768px), and Mobile (375px) render without horizontal overflow.
- [ ] Mobile navbar collapses/expands cleanly; dashboard sidebar opens as an offcanvas drawer on small screens.
- [ ] Images scale cleanly with `object-fit: cover` and forms/buttons remain comfortably tappable.

---

## Git & GitHub Push Instructions

```powershell
# 1. Initialize Git repository (if not already initialized)
git init

# 2. Verify .env, venv/, *.sqlite3, and media uploads are ignored
git status

# 3. Stage and commit
git add .
git commit -m "Week 1: Initialize Django project and build salon website pages"

# 4. Connect your GitHub remote and push
git remote add origin https://github.com/<your-username>/<your-repo>.git
git branch -M main
git push -u origin main
```

Before pushing, confirm `git ls-files .env` returns empty output so no local secrets are tracked.

---

## Status Note

The full Django project source code, templates, CSS/JS, SVG brand assets, initial migrations, `seed_demo` command, and automated tests are included in this workspace. Execute the local setup, `migrate`, `test`, `runserver`, manual browser verification, and `git push` commands in your local PowerShell terminal to verify and publish the repository.
#   S t u d i o F l o w - S a l o n - a n d - S t u d i o - M a n a g e m e n t - S y s t e m  
 