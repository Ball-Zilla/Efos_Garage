from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required, login_user, logout_user

from . import db
from .forms import changePassword, login_form, signup_form
from .models import User

auth = Blueprint('auth', __name__)


@auth.route('/login', methods=['GET', 'POST'])
def login():
    form = login_form()

    if form.validate_on_submit():
        email = form.email.data
        password = form.password.data

        user = User.query.filter_by(email=email).first()

        if user:
            if user.check_password(password):
                flash('Logged in successfully!', 'success')
                login_user(user)
                return redirect(url_for('views.home'))
            flash('Incorrect password', 'danger')
        else:
            flash('User does not exist', 'danger')

    return render_template('login.html', form=form)


@auth.route('/sign-up', methods=['GET', 'POST'])
def sign_up():
    form = signup_form()
    if form.validate_on_submit():
        email = form.email.data
        username = form.username.data
        password1 = form.password1.data
        password2 = form.password2.data

        new_user = User()
        new_user.email = email
        new_user.username = username
        new_user.password = password2
        if User.query.count() == 0:
            new_user.is_admin = True

        try:
            db.session.add(new_user)
            db.session.commit()
            flash('User created successfully. You can log in now.', 'success')
            return redirect(url_for('auth.login'))
        except Exception:
            db.session.rollback()
            flash('User already exists', 'danger')

    return render_template('signup.html', form=form)


@auth.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return redirect(url_for('views.home'))


@auth.route('/profile/<int:user_id>')
@login_required
def profile(user_id):
    if user_id != current_user.id:
        flash('You can only view your own profile.', 'danger')
        return redirect(url_for('auth.profile', user_id=current_user.id))

    user = db.session.get(User, user_id)
    if user is None:
        flash('User not found.', 'danger')
        return redirect(url_for('views.home'))

    return render_template('profile.html', user=user)


@auth.route('/change-password/<int:user_id>', methods=['GET', 'POST'])
@login_required
def change_password(user_id):
    if user_id != current_user.id:
        flash('You can only change your own password.', 'danger')
        return redirect(url_for('auth.profile', user_id=current_user.id))

    user = db.session.get(User, user_id)
    if user is None:
        flash('User not found.', 'danger')
        return redirect(url_for('views.home'))

    form = changePassword()
    if form.validate_on_submit():
        old_password = form.old_password.data
        new_password1 = form.new_password1.data
        new_password2 = form.new_password2.data

        if not user.check_password(old_password):
            flash('Incorrect password', 'danger')
        else:
            user.password = new_password2
            db.session.commit()
            flash('Password changed successfully', 'success')
            return redirect(url_for('auth.profile', user_id=user.id))

    return render_template('changePassword.html', form=form)
