import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


def _require_secret_key():
    secret = os.environ.get('SECRET_KEY')
    if secret:
        return secret
    if os.environ.get('FLASK_DEBUG', 'true').lower() == 'true':
        return 'dev-only-change-me'
    raise ValueError('SECRET_KEY environment variable must be set when FLASK_DEBUG is false')


class Config:
    SECRET_KEY = _require_secret_key()
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f'sqlite:///{BASE_DIR / "database.sqlite3"}',
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_FOLDER = BASE_DIR / os.environ.get('UPLOAD_FOLDER', 'media')
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_UPLOAD_MB', 16)) * 1024 * 1024

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = os.environ.get('FLASK_DEBUG', 'true').lower() != 'true'

    WTF_CSRF_ENABLED = True
