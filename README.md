# To-Do List Web App

A lightweight, account-based to-do list web application built with Flask. Users can create lists, manage tasks, and mark items as complete, with every list and item scoped to the signed-in account.

## Features

- Create, rename, and delete personal to-do lists
- Add, edit, complete, and delete tasks
- Separate open and completed items within each list
- Secure signup, login, logout, and remember-me sessions
- Password hashing with Werkzeug
- CSRF protection for form submissions
- Ownership checks on lists and items
- SQLite for local development and PostgreSQL for deployment

## Tech Stack

- Python 3
- Flask
- Flask-SQLAlchemy
- Flask-Login
- Flask-WTF
- SQLite / PostgreSQL
- Gunicorn
- HTML and CSS

## Getting Started

### Prerequisites

- Python 3.9 or newer
- `pip`

### Local Setup

```bash
git clone https://github.com/Kasera001/-to-do-list-web-app-.git todo-app
cd -to-do-list-web-app-
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\Activate.ps1  # Windows PowerShell
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

The app uses `sqlite:///todo.db` by default and creates the required database tables automatically on startup.

### Optional Seed Data

A development seed creates a demo user and example lists:

```bash
python seed.py
```

Demo credentials:

- Email: `judge@example.com`
- Password: `JudgePass123`

## Environment Variables

| Variable | Description | Default |
| --- | --- | --- |
| `SECRET_KEY` | Secret key used to sign sessions and CSRF tokens | `dev-secret-key` |
| `DATABASE_URL` | SQLAlchemy database URL | `sqlite:///todo.db` |
| `FLASK_ENV` | Set to `production` to enable production cookie behavior | Not set |

Example `.env`:

```dotenv
SECRET_KEY=replace-with-a-long-random-value
DATABASE_URL=sqlite:///todo.db
FLASK_ENV=development
```

For production, always set a strong, unique `SECRET_KEY` and use a persistent database.

## Running with Gunicorn

```bash
gunicorn app:app
```

The app also accepts a PostgreSQL URL from `DATABASE_URL`. URLs beginning with `postgres://` are automatically converted to `postgresql://`.

## Project Structure

```text
.
├── app.py               # Flask application, models, routes, and authentication
├── seed.py              # Optional demo data and demo account
├── requirements.txt     # Python dependencies
├── templates/           # Jinja HTML templates
│   ├── base.html
│   ├── login.html
│   ├── signup.html
│   ├── lists.html
│   └── list_detail.html
└── static/
    └── style.css        # Application styles
```

## Security

- Passwords are hashed before storage
- Sessions use HTTP-only cookies
- CSRF protection is enabled
- Secure and SameSite cookie settings are applied
- List and item queries verify ownership by the signed-in user

## Contributing

1. Fork the repository.
2. Create a feature branch.
3. Make your changes and test them locally.
4. Open a pull request describing the update.
