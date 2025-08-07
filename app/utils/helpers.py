import os
from datetime import datetime
from sqlalchemy import func
from flask_login import current_user

from app import db
from app.models import Upload, Feedback, User


# --- DATABASE-BASED HELPERS ---

def get_all_uploads():
    return Upload.query.order_by(Upload.timestamp.desc()).all()


def get_all_feedbacks():
    return Feedback.query.order_by(Feedback.submitted_at.desc()).all()


def get_pending_feedback_count():
    if current_user.is_authenticated and current_user.role == 'admin':
        return Feedback.query.filter_by(status='Pending').count()
    else:
        return Feedback.query.filter_by(status='Pending', user_email=current_user.email).count()


def calculate_storage_used_percent():
    total_mb = 500  # Example: 500MB limit
    uploads = Upload.query.with_entities(func.sum(Upload.filesize)).scalar() or 0
    used_mb = round(uploads / (1024 * 1024), 2)
    remaining_mb = round(total_mb - used_mb, 2)
    percent_used = round((used_mb / total_mb) * 100, 2)
    return used_mb, remaining_mb, percent_used


def get_user_count():
    return User.query.count()


# --- FILESYSTEM-BASED HELPERS (OPTIONAL fallback or direct use) ---

def get_uploads_from_filesystem(upload_folder="app/static/uploads"):
    uploads = []
    for root, dirs, files in os.walk(upload_folder):
        for file in files:
            filepath = os.path.join(root, file)
            if os.path.isfile(filepath):
                uploads.append({
                    'filename': file,
                    'path': filepath,
                    'size_mb': round(os.path.getsize(filepath) / (1024 * 1024), 2),
                    'uploaded_on': datetime.fromtimestamp(os.path.getctime(filepath)).strftime('%Y-%m-%d %H:%M:%S')
                })
    return sorted(uploads, key=lambda x: os.path.getctime(x['path']), reverse=True)


def get_total_file_storage_used(upload_folder="app/static/uploads"):
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(upload_folder):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            if os.path.isfile(fp):
                total_size += os.path.getsize(fp)
    return total_size / (1024 * 1024)  # Return in MB

