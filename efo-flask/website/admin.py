import uuid
from pathlib import Path

from flask import Blueprint, current_app, flash, redirect, render_template, request, send_from_directory, url_for
from flask_login import current_user, login_required
from sqlalchemy.orm import joinedload
from werkzeug.utils import secure_filename

from . import db
from .decorators import admin_required
from .forms import add_car_form
from .models import Cars

admin = Blueprint('admin', __name__)


def _save_upload(file):
    file_name = secure_filename(file.filename)
    unique_name = f'{uuid.uuid4().hex}_{file_name}'
    upload_dir = Path(current_app.config['UPLOAD_FOLDER'])
    file_path = upload_dir / unique_name
    file.save(file_path)
    return unique_name


@admin.route('/add-car', methods=['GET', 'POST'])
@login_required
@admin_required
def add_car():
    form = add_car_form()
    if request.method == 'POST' and form.validate_on_submit():
        file = form.product_image.data
        if not file:
            flash('Product image is required.', 'danger')
            return render_template('add_car.html', form=form)

        file_path = _save_upload(file)

        new_car = Cars(
            year=form.year.data,
            current_price=form.current_price.data,
            previous_price=form.previous_price.data,
            in_stock=form.in_stock.data,
            discount_sale=form.discount_sale.data,
            name=form.name.data,
            exterior_color=form.exterior_color.data,
            interior_color=form.interior_color.data,
            engine=form.engine.data,
            transmission=form.transmission.data,
            fuel_type=form.fuel_type.data,
            vin_number=form.vin_number.data,
            mileage=form.mileage.data,
            product_image=file_path,
        )

        try:
            db.session.add(new_car)
            db.session.commit()
            flash(f'Car {new_car.name} added successfully', 'success')
            return redirect(url_for('admin.view_cars'))
        except Exception:
            db.session.rollback()
            flash('Car not added.', 'danger')

    return render_template('add_car.html', form=form)


@admin.route('/view-cars', methods=['GET'])
@login_required
@admin_required
def view_cars():
    cars = Cars.query.order_by(Cars.date_created.desc()).all()
    return render_template('view_cars.html', cars=cars)


@admin.route('/delete-car/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete_car(id):
    car_del = db.session.get(Cars, id)
    if car_del is None:
        flash('Car not found', 'danger')
        return redirect(url_for('admin.view_cars'))

    try:
        db.session.delete(car_del)
        db.session.commit()
        flash('Car deleted successfully', 'success')
    except Exception:
        db.session.rollback()
        flash('Car not deleted', 'danger')

    return redirect(url_for('admin.view_cars'))


@admin.route('/edit-car/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_car(id):
    car = db.session.get(Cars, id)
    if car is None:
        flash('Car not found', 'danger')
        return redirect(url_for('admin.view_cars'))

    form = add_car_form(obj=car)

    if request.method == 'POST' and form.validate_on_submit():
        car.name = form.name.data
        car.exterior_color = form.exterior_color.data
        car.interior_color = form.interior_color.data
        car.engine = form.engine.data
        car.transmission = form.transmission.data
        car.fuel_type = form.fuel_type.data
        car.vin_number = form.vin_number.data
        car.mileage = form.mileage.data
        car.year = form.year.data
        car.current_price = form.current_price.data
        car.previous_price = form.previous_price.data
        car.in_stock = form.in_stock.data
        car.discount_sale = form.discount_sale.data

        file = form.product_image.data
        if file:
            car.product_image = _save_upload(file)

        try:
            db.session.commit()
            flash(f'{car.name} updated successfully', 'success')
            return redirect(url_for('admin.view_cars'))
        except Exception:
            db.session.rollback()
            flash('Car not updated', 'danger')

    return render_template('edit_car.html', form=form, car=car)
