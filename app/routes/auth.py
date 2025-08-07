from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required
from app.models import User
from app import db
from app.utils.token import generate_reset_token, verify_reset_token

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

# ---------- Login ----------
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard.dashboard'))
        else:
            flash('Invalid credentials')
    return render_template('login.html')


# ---------- Signup ----------
@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        role = request.form.get('role', 'staff')  # Default role

        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(email=email, password=hashed_password, role=role)

        db.session.add(new_user)
        db.session.commit()

        flash('Account created. Please log in.')
        return redirect(url_for('auth.login'))
    return render_template('signup.html')


# ---------- Logout ----------
@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))


# ---------- Forgot Password ----------
@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()
        if user:
            token = generate_reset_token(user.email)
            reset_url = url_for('auth.reset_password', token=token, _external=True)

            # Call function to send email (this is mock for now)
            send_reset_email(user.email, reset_url)

            flash('Password reset link has been sent to your email.', 'success')
        else:
            flash('Email not found.', 'danger')
    return render_template('auth/forgot_password.html')


# ---------- Reset Password ----------
@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    email = verify_reset_token(token)
    if not email:
        flash("Invalid or expired token.", "danger")
        return redirect(url_for('auth.forgot_password'))

    if request.method == 'POST':
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user:
            user.password = generate_password_hash(password, method='pbkdf2:sha256')
            db.session.commit()
            flash("Password has been reset. Please login.", "success")
            return redirect(url_for('auth.login'))

    return render_template('reset_password.html')


# ---------- Email Sending Utility (Mock) ----------
def send_reset_email(to_email, reset_url):
    # In production, integrate with Flask-Mail or SendGrid
    print(f"🔗 Reset link for {to_email}: {reset_url}")
