# TeamFinder

A Django web app where developers publish project ideas, find teammates and join each other's projects. The interface is in Russian.

![Project list](docs/projects.png)

## Features

- **Accounts:** registration and login by email, editable profiles and automatically generated avatars
- **Projects:** create, edit and complete projects, with open and closed statuses
- **Teamwork:** join or leave open projects and see who is taking part
- **Favorites:** save projects without reloading the page
- **People search:** filter users by shared projects and favorites
- **Privacy:** contact details are visible only to logged-in users

![Project page](docs/project-details.png)

*Screenshots use sample data.*

## Tech stack

- Python 3.10+, Django 5.2
- SQLite
- Django templates, CSS and vanilla JavaScript
- Pillow for avatar generation

## Run locally

```bash
git clone https://github.com/xcmc1990-design/team-finder.git
cd team-finder
python -m venv venv
```

Activate the virtual environment:

```bash
venv\Scripts\activate         # Windows
source venv/bin/activate      # Linux and macOS
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and replace `SECRET_KEY` with your own value. You can generate one with:

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

Create the database and start the server:

```bash
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000>.

## Tests

```bash
python manage.py test
```

## Project structure

```text
apps/
  core/        shared constants, pagination and validators
  projects/    projects, participation and favorites
  users/       accounts, profiles and avatars
static/        CSS and JavaScript
teamfinder/    settings and root URLs
templates/     HTML templates
```

## About

Originally built as a Yandex Practicum course project, then cleaned up and extended with tests.

**Abdifatah Mohamed Abdirahman** – [@xcmc1990-design](https://github.com/xcmc1990-design)
