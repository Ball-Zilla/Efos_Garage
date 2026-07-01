from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, send_from_directory, url_for
from flask_login import current_user, login_required
from sqlalchemy.orm import joinedload
from werkzeug.utils import safe_join

from . import db
from .models import Cars, Cart

views = Blueprint('views', __name__)


@views.route('/media/<path:filename>')
def get_media(filename):
    upload_dir = current_app.config['UPLOAD_FOLDER']
    safe_path = safe_join(str(upload_dir), filename)
    if safe_path is None:
        abort(404)
    return send_from_directory(str(upload_dir), filename)


def _get_owned_cart_item(cart_id):
    item = Cart.query.options(joinedload(Cart.car)).get(cart_id)
    if item is None or item.user_id != current_user.id:
        return None
    return item


@views.route('/')
def home():
    cars = Cars.query.filter_by(discount_sale=True).all()
    return render_template('home.html', cars=cars)


@views.route('/car/<int:id>')
def car(id):
    car = db.session.get(Cars, id)
    if car is None:
        abort(404)
    return render_template('car.html', car=car)


@views.route('/add-to-cart/<int:id>')
@login_required
def add_to_cart(id):
    car = db.session.get(Cars, id)
    if car is None:
        flash('Car not found.', 'danger')
        return redirect(request.referrer or url_for('views.home'))

    car_exists = Cart.query.filter_by(car_id=id, user_id=current_user.id).first()

    if car_exists:
        try:
            car_exists.quantity += 1
            db.session.commit()
            flash(f'{car_exists.car.name} added to cart.', 'success')
        except Exception:
            db.session.rollback()
            flash(f'Unable to add {car_exists.car.name} to cart.', 'danger')
        return redirect(request.referrer or url_for('views.show_cart'))

    new_cart_item = Cart(quantity=1, user_id=current_user.id, car_id=car.id)

    try:
        db.session.add(new_cart_item)
        db.session.commit()
        flash(f'{car.name} added to cart.', 'success')
    except Exception:
        db.session.rollback()
        flash(f'Unable to add {car.name} to cart.', 'danger')

    return redirect(request.referrer or url_for('views.show_cart'))


@views.route('/cart')
@login_required
def show_cart():
    cart = Cart.query.filter_by(user_id=current_user.id).all()
    amount = sum(item.quantity * item.car.current_price for item in cart)
    return render_template('cart.html', cart=cart, amount=amount, total_amount=amount * 1.07)


@views.route('/remove-from-cart/<int:id>')
@login_required
def remove_from_cart(id):
    car = _get_owned_cart_item(id)
    if car is None:
        flash('Item not found in cart.', 'danger')
        return redirect(url_for('views.show_cart'))

    car_name = car.car.name
    try:
        db.session.delete(car)
        db.session.commit()
        flash(f'{car_name} removed from cart.', 'success')
    except Exception:
        db.session.rollback()
        flash(f'Unable to remove {car_name} from cart.', 'danger')

    return redirect(url_for('views.show_cart'))


@views.route('/update-cart/<int:id>', methods=['POST'])
@login_required
def update_cart(id):
    car = _get_owned_cart_item(id)
    if car is None:
        flash('Item not found in cart.', 'danger')
        return redirect(url_for('views.show_cart'))

    try:
        quantity = int(request.form.get('quantity', 1))
        if quantity < 1:
            flash('Quantity must be at least 1.', 'danger')
            return redirect(url_for('views.show_cart'))
        car.quantity = quantity
        db.session.commit()
        flash(f'{car.car.name} updated in cart.', 'success')
    except (ValueError, TypeError):
        db.session.rollback()
        flash(f'Unable to update {car.car.name} in cart.', 'danger')

    return redirect(url_for('views.show_cart'))


@views.route('/minus-from-cart/<int:id>')
@login_required
def minus_from_cart(id):
    car = _get_owned_cart_item(id)
    if car is None:
        flash('Item not found in cart.', 'danger')
        return redirect(url_for('views.show_cart'))

    car_name = car.car.name

    try:
        if car.quantity == 1:
            db.session.delete(car)
            db.session.commit()
            flash(f'{car_name} removed from cart.', 'success')
        else:
            car.quantity -= 1
            db.session.commit()
            flash(f'{car_name} quantity decreased by 1.', 'success')
    except Exception:
        db.session.rollback()
        flash(f'Unable to decrease quantity of {car_name}.', 'danger')

    return redirect(url_for('views.show_cart'))


@views.route('/plus-to-cart/<int:id>')
@login_required
def plus_to_cart(id):
    car = _get_owned_cart_item(id)
    if car is None:
        flash('Item not found in cart.', 'danger')
        return redirect(url_for('views.show_cart'))

    try:
        car.quantity += 1
        db.session.commit()
        flash(f'{car.car.name} quantity increased by 1.', 'success')
    except Exception:
        db.session.rollback()
        flash(f'Unable to increase quantity of {car.car.name}.', 'danger')

    return redirect(url_for('views.show_cart'))
