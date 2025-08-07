from functools import wraps
from flask import redirect, url_for, flash, render_template
from flask_login import current_user
from flask import Blueprint

from flask import Flask
app = Flask(__name__)  # only if this isn't in blueprint context

# Decorator definition
def role_required(required_role):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Login required.', 'danger')
                return redirect(url_for('auth.login'))

            if current_user.role != required_role:
                flash('Access denied: insufficient permissions.', 'warning')
                return redirect(url_for('dashboard.dashboard'))

            return view_func(*args, **kwargs)
        return wrapper
    return decorator

# Usage in route
@app.route('/admin')
@role_required('admin')
def admin_dashboard():
    return render_template('admin.html')
