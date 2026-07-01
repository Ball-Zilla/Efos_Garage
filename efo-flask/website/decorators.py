from functools import wraps

from flask import render_template
from flask_login import current_user


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            return render_template('404.html'), 403
        return f(*args, **kwargs)

    return decorated_function
