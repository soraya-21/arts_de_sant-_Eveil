# Arts de santé & d'éveil — plateforme des thérapeutes (Django)

Directory of practitioners (thérapeutes) across the UEMOA countries, France, Canada and the United States, with:

- **Accueil**: home page with live counts (published practitioners, countries, specialities)
- **Praticiens**: directory filtered by country → city, speciality, title, plus an accent-insensitive search
- **Inscription praticiens**: sign-up form. Entries stay hidden until a co-admin publishes them
- **Inscription utilisateurs**: sign-up for members (kept private, shown only in the admin)
- **Coadministration** (`/admin/`): approve or remove practitioners, manage countries, cities and interests

## Quick start

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate            # creates the tables and loads countries, cities and interests
python manage.py charger_demo       # optional: 12 fictional, already-published practitioners
python manage.py createsuperuser    # co-admin account for /admin/
python manage.py runserver
```

Tests: `python manage.py test annuaire`

## Configuration (environment variables)

| Variable | Default | Purpose |
|---|---|---|
| `DJANGO_DEBUG` | `true` | Set to `false` in production |
| `DJANGO_SECRET_KEY` | dev key when debugging | **Required** when `DEBUG` is off |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated |
| `ANNUAIRE_DEMO` | same as `DEBUG` | Shows the “fictional practitioners” banner |

## Layout

```
config/                 settings, urls
annuaire/
  models.py             Pays, Ville, CentreInteret, Praticien, Utilisateur
  forms.py              sign-up forms (country → city, “other city”, phone checks)
  views.py              4 pages; the directory returns a partial for live filtering
  admin.py              publish / unpublish actions
  migrations/0002_…     reference data (countries, cities, interests)
  management/commands/charger_demo.py
  templates/annuaire/   pages + partials
  static/annuaire/      site.css, site.js (progressive enhancement)
```
