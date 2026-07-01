from flask import Flask, render_template, url_for
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

from .config import Config

db = SQLAlchemy()
csrf = CSRFProtect()


def create_default_admin(admin_email='admin@garage.local', admin_username='admin', admin_password='admin123'):
    """Create a default admin user if no admin exists in the database."""
    from .models import User
    
    # Check if admin already exists
    admin_exists = User.query.filter_by(is_admin=True).first()
    
    if admin_exists:
        print(f'✓ Admin user already exists: {admin_exists.username}')
        return admin_exists
    
    # Create new admin user
    admin = User()
    admin.email = admin_email
    admin.username = admin_username
    admin.password = admin_password
    admin.is_admin = True
    
    try:
        db.session.add(admin)
        db.session.commit()
        print(f'✓ Default admin user created successfully!')
        print(f'  Email: {admin_email}')
        print(f'  Username: {admin_username}')
        print(f'  Password: {admin_password}')
        print(f'  ⚠️  IMPORTANT: Change the admin password after first login!')
        return admin
    except Exception as e:
        db.session.rollback()
        print(f'✗ Error creating admin user: {e}')
        return None


def create_database():
    from . import models  # noqa: F401 — register models with SQLAlchemy

    db.create_all()
    print('Database created!')
    
    # Create default admin user
    create_default_admin()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    Config.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template('404.html'), 404

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    @login_manager.user_loader
    def load_user(id):
        from .models import User
        return db.session.get(User, int(id))

    from .admin import admin
    from .auth import auth
    from .views import views

    app.register_blueprint(views, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/')
    app.register_blueprint(admin, url_prefix='/')

    @app.cli.command('init-db')
    def init_db_command():
        create_database()

    @app.cli.command('create-admin')
    def create_admin_command():
        """CLI command to create or reset admin user."""
        import click
        
        email = click.prompt('Admin email', default='admin@garage.local')
        username = click.prompt('Admin username', default='admin')
        password = click.prompt('Admin password', hide_input=True, confirmation_prompt=True)
        
        admin = create_default_admin(email, username, password)
        if admin:
            click.echo('✓ Admin user created successfully!')
        else:
            click.echo('✗ Failed to create admin user')

    @app.context_processor
    def inject_cart():
        from flask_login import current_user

        from .models import Cart

        if current_user.is_authenticated:
            cart = Cart.query.filter_by(user_id=current_user.id).all()
        else:
            cart = []
        return dict(cart=cart)

    @app.template_filter('media_url')
    def media_url(path):
        if not path:
            return ''
        from pathlib import Path

        return url_for('views.get_media', filename=Path(path).name)

    return app
