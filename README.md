# Art de Santé & d’Éveil, annuaire des thérapeutes (Django)

Reproduction in Django of the Wix Studio interface (art-de-sante-eveil.wixstudio.com):

- **Accueil** (`/`): welcome banner, link to the directory and to sign-up
- **Répertoire** (`/repertoire/`): profile cards (photo, category, city and country, description,
  consultation mode, languages, phone and email if the practitioner allowed it), search by
  category, country and city, 10 cards per page
- **Inscription** (`/inscription/`): practitioner sign-up, with optional square-cropped photo,
  short introduction, and Oui/Non choices for publishing the phone number and the email
- **Support**: dialog with the support address (`ANNUAIRE_SUPPORT_EMAIL`)
- **Coadministration** (`/admin/`): accept, refuse or remove practitioners

## Moderation by email

1. A practitioner signs up → status *En attente*.
2. Every co-admin gets an email with a signed link (valid 30 days) to a page showing the card as it
   will be published, with **Accepter** / **Refuser** and an optional refusal reason. Opening the
   link changes nothing; only the buttons do. Recipients: active staff accounts with an email
   address, plus `ANNUAIRE_COADMINS`.
3. If they gave an email address, the practitioner is told when the request is accepted or refused.

The admin list has the same actions (*Valider*, *Refuser*, both send the email; *Retirer du répertoire*, no email).
A failed email is logged and never blocks a sign-up or a decision.

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate            # tables + countries of the world, grouped by continent
python manage.py charger_demo       # optional, local only: 12 fictional, published practitioners
python manage.py createsuperuser    # co-admin account for /admin/ (give it an email address)
python manage.py runserver
```

Tests: `python manage.py test annuaire`

## Configuration (environment variables)

| Variable | Default | Purpose |
|---|---|---|
| `DJANGO_DEBUG` | `true` | Set to `false` in production |
| `DJANGO_SECRET_KEY` | dev key when debugging | **Required** when `DEBUG` is off |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated |
| `ANNUAIRE_SUPPORT_EMAIL` | address from the Wix page | Shown in the Support dialog and in emails |
| `ANNUAIRE_COADMINS` | empty | Extra comma-separated addresses notified of new sign-ups |
| `EMAIL_HOST` | empty | SMTP server. Empty = emails are printed in the console |
| `EMAIL_PORT` / `EMAIL_USE_TLS` | `587` / `true` | |
| `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` | empty | SMTP login (for Gmail: an *app password*) |
| `DEFAULT_FROM_EMAIL` | `EMAIL_HOST_USER` | Sender shown to recipients |

## Profile photos in production

Photos are stored in `media/portraits/`. In development Django serves them; in production the web
server must serve `/media/` from the `media/` folder (on PythonAnywhere: *Web* tab → *Static files*,
URL `/media/`, directory `/home/<user>/<project>/media`).

## Layout

```
config/                 settings, urls
annuaire/
  models.py             Pays, Praticien (+ Utilisateur, CentreInteret: legacy, admin only)
  forms.py              sign-up form, photo cropping (Pillow)
  views.py              accueil, repertoire, inscription, moderation page
  moderation.py         accept / refuse / remove + emails
  admin.py              co-admin actions
  migrations/0005_…     countries of the world, grouped by continent
  management/commands/charger_demo.py
  templates/annuaire/   pages, profile card partial, email texts
  static/annuaire/      site.css, site.js, arbre.jpeg (logo)
```
