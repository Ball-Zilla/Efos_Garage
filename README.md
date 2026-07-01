# Efo's Garage

A Flask-based car marketplace where users can browse vehicles, manage a shopping cart, and authenticate. Admins can add, edit, and delete car listings with image uploads.

## Features

- Browse discounted cars on the homepage
- View detailed car listings
- User registration, login, and profile management
- Shopping cart (add, remove, update quantities)
- Admin inventory management (CRUD for cars)

## Project Structure

```
efo-flask/
├── app.py                  # Application entry point
├── wsgi.py                 # Production WSGI entry point
├── requirements.txt
├── .env.example            # Environment variable template
└── website/
    ├── __init__.py         # App factory, DB, LoginManager
    ├── config.py           # Configuration from environment
    ├── models.py           # User, Cars, Cart, Orders
    ├── forms.py            # WTForms definitions
    ├── decorators.py       # Authorization decorators
    ├── views.py            # Storefront and cart routes
    ├── auth.py             # Authentication routes
    ├── admin.py            # Admin car management
    ├── templates/
    └── static/
```

## Requirements

- Python 3.10+
- pip

## Setup

1. Clone the repository and enter the app directory:

   ```bash
   cd efo-flask
   ```

2. Create and activate a virtual environment:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy the environment template and set your values:

   ```bash
   cp .env.example .env
   ```

   Generate a secret key:

   ```bash
   python3 -c "import secrets; print(secrets.token_hex(32))"
   ```

   Paste the output into `SECRET_KEY` in your `.env` file.

5. Initialize the database (first run only):

   ```bash
   flask --app app init-db
   ```

   The first registered user automatically receives admin privileges.

6. Run the development server:

   ```bash
   python3 app.py
   ```

   Or:

   ```bash
   flask --app app run
   ```

   Open [http://127.0.0.1:5000](http://127.0.0.1:5000).

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SECRET_KEY` | Production | — | Flask session signing key. Required when `FLASK_DEBUG=false`. |
| `FLASK_DEBUG` | No | `true` | Enable Flask debug mode. Set to `false` in production. |
| `DATABASE_URL` | No | `sqlite:///database.sqlite3` | SQLAlchemy database URI |
| `UPLOAD_FOLDER` | No | `media` | Directory for uploaded car images (relative to `efo-flask/`) |
| `MAX_UPLOAD_MB` | No | `16` | Maximum upload size in megabytes |

## Production Deployment

1. Set `FLASK_DEBUG=false` and a strong `SECRET_KEY`.
2. Use a production database (PostgreSQL recommended) via `DATABASE_URL`.
3. Serve with a WSGI server:

   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:8000 wsgi:app
   ```

4. Place a reverse proxy (nginx, Caddy) in front with HTTPS enabled.

## Security Notes

- Never commit `.env`, `database.sqlite3`, or uploaded media files.
- Admin access is controlled by the `is_admin` flag on the `User` model (first signup is auto-promoted).
- All state-changing forms use CSRF protection.
- Cart and profile routes enforce ownership checks.

## Known Limitations

- Checkout and payment processing are not yet implemented (`Orders` model and IntaSend SDK are scaffolded only).
- No database migrations (Flask-Migrate) — if you upgrade from an older version, delete `database.sqlite3` and run `flask --app app init-db` again.

## License

All rights reserved.
