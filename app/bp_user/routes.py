from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required
from werkzeug.security import check_password_hash
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename
from app.bp_user.forms import LoginForm, RegisterForm, ProfileForm, PasswordResetForm
from models.database import db
from models.data_classes import User
from flask_login import current_user
from flask import current_app
import os

user_bp = Blueprint(
    'user_bp',
    __name__,
    url_prefix='/user',
    template_folder='templates'
)

@user_bp.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()

    if form.validate_on_submit():
        user_name = form.user_name.data.strip()
        email = form.email.data.strip()
        user_type = form.user_type.data

        print("🔍 Checking existing user...")
        existing = db.select_one('salon_user', f"email = '{email}' OR user_name = '{user_name}'")

        if existing:
            flash("Email or username already registered.", "error")
            return render_template('register.html', form=form)

        hashed_password = generate_password_hash(form.password.data)

        # Base fields
        keys = 'user_name, email, password, phone_number, address, age, user_type, user_image'
        values = [
            user_name,
            email,
            hashed_password,
            form.phone_number.data,
            form.address.data,
            int(form.age.data),
            user_type,
            'default_pfp.png'
        ]

        # Add extra fields if professional
        if user_type == 'professional':
            keys += ', pay_rate, speciality'
            values.extend([
                form.pay_rate.data,
                form.speciality.data
            ])

        print("📝 Inserting user into DB...")
        success = db.insert('salon_user', keys, values)

        if success:
            flash("Account created! You can now log in.", "success")
            return redirect(url_for('user_bp.login'))
        else:
            flash("Registration failed. Please try again.", "error")
            print("❌ Insert failed — check console or DB constraints.")

    elif request.method == 'POST':
        print("⚠️ Form submission failed:")
        print("Errors:", form.errors)

    return render_template('register.html', form=form)

@user_bp.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data
        password = form.password.data

        user_status = db.select_column_value('salon_user', 'active', f"email = '{email}'")
        if user_status == 0:
            flash("Your account is inactive. Please contact support.", "error")
            return render_template('login.html', form=form)

        try:
            cursor = db.db_conn().cursor()
            cursor.execute("SELECT * FROM salon_user WHERE email = %s", (email,))
            row = cursor.fetchone()

            if not row:
                flash("Invalid email or password.", "error")
                return render_template('login.html', form=form)

            colnames = [desc[0] for desc in cursor.description]
            user_data = dict(zip(colnames, row))

            if not check_password_hash(user_data['password'], password):
                flash("Invalid email or password.", "error")
                return render_template('login.html', form=form)

            user = User(
                user_id=user_data['user_id'],
                user_name=user_data['user_name'],
                email=user_data['email'],
                password=user_data['password'],
                user_type=user_data['user_type'],
                active=user_data['active'],
                access_level=user_data['access_level'],
                user_image=user_data['user_image'],
                phone_number=user_data['phone_number'],
                address=user_data['address'],
                age=user_data['age'],
                pay_rate=user_data.get('pay_rate'),
                speciality=user_data.get('speciality')
            )

            login_user(user)
            flash("Login successful!", "success")
            return redirect(url_for('main_bp.home'))

        except Exception as e:
            print(f"❌ Login error: {e}", flush=True)
            flash("An unexpected error occurred during login.", "error")

    return render_template('login.html', form=form)

@user_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "success")
    return redirect(url_for('user_bp.login'))

from flask_login import current_user

@user_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    profile_form = ProfileForm()
    reset_form = PasswordResetForm()
    return render_template('profile.html', user=current_user, form=profile_form, reset_form=reset_form)

@user_bp.route('/profile/update', methods=['POST'])
@login_required
def update_profile():
    form = ProfileForm(obj=current_user)
    updates = []

    if form.user_name.data:
        updates.append(f"user_name = '{form.user_name.data}'")
    if form.email.data:
        updates.append(f"email = '{form.email.data}'")
    if form.phone_number.data:
        updates.append(f"phone_number = '{form.phone_number.data}'")
    if form.address.data:
        updates.append(f"address = '{form.address.data}'")
    if form.age.data is not None:
        updates.append(f"age = {int(form.age.data)}")
    if current_user.is_professional():
        if form.pay_rate.data is not None:
            updates.append(f"pay_rate = {form.pay_rate.data}")
        if form.speciality.data:
            updates.append(f"speciality = '{form.speciality.data.strip()}'")

    # Handle profile image upload
    if form.image.data:
        file = form.image.data
        filename = secure_filename(file.filename)
        save_path = os.path.join(current_app.root_path, 'static', 'images', 'profile_pics', filename)
        file.save(save_path)
        updates.append(f"user_image = '{filename}'")

    # If there are updates, apply them
    if updates:
        update_str = ", ".join(updates)
        success = db.update("salon_user", update_str, f"user_id = {current_user.id}")
        if success:
            flash("Profile updated!", "success")
        else:
            flash("Failed to update profile.", "error")
    else:
        flash("No changes detected.", "warning")

    return redirect(url_for('user_bp.profile'))

@user_bp.route('/profile/reset_password', methods=['POST'])
@login_required
def reset_password():
    form = PasswordResetForm()

    if form.validate_on_submit():
        cursor = db.db_conn().cursor()
        cursor.execute("SELECT password FROM salon_user WHERE user_id = %s", (current_user.id,))
        stored_hash = cursor.fetchone()[0]

        if not check_password_hash(stored_hash, form.old_password.data):
            flash("Old password is incorrect.", "error")
            return redirect(url_for('user_bp.profile'))

        new_hashed = generate_password_hash(form.new_password.data)
        success = db.update("salon_user", f"password = '{new_hashed}'", f"user_id = {current_user.id}")

        if success:
            flash("Password reset successful. You will be logged out.", "success")
            logout_user()
            return redirect(url_for('user_bp.login'))
        else:
            flash("Failed to reset password.", "error")

    return redirect(url_for('user_bp.profile'))