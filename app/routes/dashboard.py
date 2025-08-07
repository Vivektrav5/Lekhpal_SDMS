from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Upload, Feedback
from app.utils.helpers import (
    get_all_uploads,
    get_all_feedbacks,
    get_pending_feedback_count,
    calculate_storage_used_percent,
    get_user_count
)
from app.utils.decorators import role_required

dashboard_bp = Blueprint('dashboard', __name__)

# --------------------------
# General User Dashboard
# --------------------------
@dashboard_bp.route('/dashboard')
@login_required
def dashboard():
    uploads = get_all_uploads()
    total = len(uploads)
    pending = get_pending_feedback_count()
    feedbacks = get_pending_feedback_count()

    used_mb, remaining_mb, percent_used = calculate_storage_used_percent()
    recent_files = uploads[-5:] if uploads else []

    labels = ['PDF', 'Image', 'CSV', 'DOCX', 'Other']
    counts = [
        sum(1 for f in uploads if f.filename.lower().endswith('.pdf')),
        sum(1 for f in uploads if f.filename.lower().endswith(('.png', '.jpg', '.jpeg'))),
        sum(1 for f in uploads if f.filename.lower().endswith('.csv')),
        sum(1 for f in uploads if f.filename.lower().endswith('.docx')),
        sum(1 for f in uploads if not f.filename.lower().endswith(('.pdf', '.png', '.jpg', '.jpeg', '.csv', '.docx')))
    ]

    return render_template(
        "dashboard.html",
        total_uploads=total,
        pending_issues=pending,
        feedback_count=feedbacks,
        storage_used=used_mb,
        storage_remaining=remaining_mb,
        storage_percent=percent_used,
        recent_uploads=recent_files,
        category_labels=labels,
        category_counts=counts
    )

# --------------------------
# Admin Dashboard
# --------------------------
@dashboard_bp.route('/admin-dashboard')
@login_required
@role_required('admin')
def admin_dashboard():
    uploads = get_all_uploads()
    feedbacks = get_all_feedbacks()
    total_files = len(uploads)
    total_feedbacks = len(feedbacks)
    total_users = get_user_count()
    pending_tickets = get_pending_feedback_count()

    used_mb, remaining_mb, percent_used = calculate_storage_used_percent()
    recent_files = uploads[-5:] if uploads else []

    category_labels = ['PDF', 'Image', 'CSV', 'DOCX', 'Other']
    category_counts = [
        sum(1 for f in uploads if f.filename.lower().endswith('.pdf')),
        sum(1 for f in uploads if f.filename.lower().endswith(('.png', '.jpg', '.jpeg'))),
        sum(1 for f in uploads if f.filename.lower().endswith('.csv')),
        sum(1 for f in uploads if f.filename.lower().endswith('.docx')),
        sum(1 for f in uploads if not f.filename.lower().endswith(('.pdf', '.png', '.jpg', '.jpeg', '.csv', '.docx')))
    ]

    filetype_labels = category_labels
    filetype_counts = category_counts

    feedback_list = [{
        'ticket_id': f.ticket_id if hasattr(f, 'ticket_id') else f.id,
        'subject': f.subject if hasattr(f, 'subject') else f.message[:30],
        'status': f.status,
        'submitted_by': f.user.email if hasattr(f, 'user') and f.user else f.user_email,
        'date': f.submitted_at.strftime("%Y-%m-%d")
    } for f in feedbacks]

    return render_template('admin_dashboard.html',
        total_files=total_files,
        total_users=total_users,
        total_feedbacks=total_feedbacks,
        pending_tickets=pending_tickets,
        storage_used=used_mb,
        storage_remaining=remaining_mb,
        storage_percent=percent_used,
        recent_uploads=recent_files,
        category_labels=category_labels,
        category_counts=category_counts,
        filetype_labels=filetype_labels,
        filetype_counts=filetype_counts,
        feedbacks=feedback_list
    )

# --------------------------
# Staff Dashboard
# --------------------------
@dashboard_bp.route('/staff-dashboard')
@login_required
@role_required('staff')
def staff_dashboard():
    my_uploads = Upload.query.filter_by(uploaded_by=current_user.email).order_by(Upload.timestamp.desc()).all()
    my_feedbacks = Feedback.query.filter_by(user_email=current_user.email).order_by(Feedback.submitted_at.desc()).all()

    used_mb, remaining_mb, percent_used = calculate_storage_used_percent()
    total_uploads = len(my_uploads)

    category_labels = ['PDF', 'Image', 'CSV', 'DOCX', 'Other']
    category_counts = [
        sum(1 for f in my_uploads if f.filename.lower().endswith('.pdf')),
        sum(1 for f in my_uploads if f.filename.lower().endswith(('.png', '.jpg', '.jpeg'))),
        sum(1 for f in my_uploads if f.filename.lower().endswith('.csv')),
        sum(1 for f in my_uploads if f.filename.lower().endswith('.docx')),
        sum(1 for f in my_uploads if not f.filename.lower().endswith(('.pdf', '.png', '.jpg', '.jpeg', '.csv', '.docx')))
    ]

    feedback_list = [{
        'ticket_id': f.id,
        'subject': f.message[:30],
        'status': f.status,
        'submitted_by': f.user_email,
        'date': f.submitted_at.strftime("%Y-%m-%d")
    } for f in my_feedbacks]

    return render_template('staff_dashboard.html',
        total_files=total_uploads,
        total_feedbacks=len(my_feedbacks),
        storage_used=used_mb,
        storage_remaining=remaining_mb,
        storage_percent=percent_used,
        recent_uploads=my_uploads[:5],
        category_labels=category_labels,
        category_counts=category_counts,
        filetype_labels=category_labels,
        filetype_counts=category_counts,
        feedbacks=feedback_list
    )

# --------------------------
# Admin Panel (Settings/Config Page)
# --------------------------
@dashboard_bp.route('/admin-panel')
@login_required
@role_required('admin')
def admin_panel():
    return render_template('admin_panel.html')
