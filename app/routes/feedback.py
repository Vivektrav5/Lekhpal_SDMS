from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_required, current_user
from app.models import Feedback
from app.extensions import db
from app.utils.notifications import send_feedback_notification
import pandas as pd
import io
import uuid

feedback_bp = Blueprint('feedback', __name__)

# ✅ Helper to generate ticket ID
def generate_ticket_id():
    return f"TKT-{uuid.uuid4().hex[:6].upper()}"


# 📩 Feedback Form (User View)
@feedback_bp.route('/feedback', methods=['GET', 'POST'])
@login_required
def feedback_form():
    if request.method == 'POST':
        subject = request.form['subject']
        message = request.form['message']
        manager_email = request.form.get('manager_email') or None

        ticket_id = generate_ticket_id()

        # Save feedback to the database
        feedback = Feedback(
            user_id=current_user.id,
            subject=subject,
            message=message,
            manager_email=manager_email,
            status='Pending',
            ticket_id=ticket_id,
            user_email=current_user.email  # ✅ Ensure this is stored for queries
        )
        db.session.add(feedback)
        db.session.commit()

        # Send notification (email/slack/teams)
        send_feedback_notification(subject, message, current_user.email, manager_email)

        flash(f'Feedback submitted successfully. Ticket ID: {ticket_id}', 'success')
        return redirect(url_for('dashboard.staff_dashboard'))  # ✅ Updated redirect target

    return render_template('feedback_form.html')


# 🛠️ Admin Feedback Panel with Status Update
@feedback_bp.route('/admin-feedback', methods=['GET', 'POST'])
@login_required
def admin_feedback():
    if current_user.role != 'admin':
        flash("Access denied: Admins only.", "danger")
        return redirect(url_for('dashboard.dashboard'))

    if request.method == 'POST':
        feedback_id = request.form.get('feedback_id')
        new_status = request.form.get('new_status')
        feedback = Feedback.query.get(feedback_id)
        if feedback:
            feedback.status = new_status
            db.session.commit()
            flash(f'Feedback status updated to {new_status}', 'success')
        return redirect(url_for('feedback.admin_feedback'))

    feedbacks = Feedback.query.order_by(Feedback.submitted_at.desc()).all()
    return render_template('admin_feedback.html', feedbacks=feedbacks)


# 📤 Export Feedback Logs to Excel
@feedback_bp.route('/admin-feedback/export')
@login_required
def export_feedback_excel():
    if current_user.role != 'admin':
        flash("Access denied: Admins only.", "danger")
        return redirect(url_for('dashboard.dashboard'))

    feedbacks = Feedback.query.all()
    data = [{
        "Ticket ID": fb.ticket_id,
        "User Email": fb.user_email,
        "Subject": fb.subject,
        "Message": fb.message,
        "Manager Email": fb.manager_email or '',
        "Status": fb.status,
        "Submitted At": fb.submitted_at.strftime('%Y-%m-%d %H:%M')
    } for fb in feedbacks]

    df = pd.DataFrame(data)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Feedback Logs')

    output.seek(0)
    return send_file(output, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                     as_attachment=True, download_name='feedback_logs.xlsx')
