from app import db
from flask_login import UserMixin
from datetime import datetime
from sqlalchemy import event

# User model with role-based access
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(10), nullable=False, default='staff')  # 'admin' or 'staff'

    def __repr__(self):
        return f"<User {self.email} - Role: {self.role}>"

# Document model for extracted content via OCR/NLP (optional)
class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    filetype = db.Column(db.String(50), nullable=False)
    size = db.Column(db.Integer)
    content = db.Column(db.Text)  # OCR/NLP extracted text
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Document {self.filename} ({self.filetype})>"

# Upload model for actual uploaded files (used in dashboards)
class Upload(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    filepath = db.Column(db.String(500), nullable=False)
    filesize = db.Column(db.Integer, nullable=False)
    filetype = db.Column(db.String(50), nullable=False)
    uploaded_by = db.Column(db.String(100), nullable=False)  # Store email
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Upload {self.filename} by {self.uploaded_by}>"

# Feedback model for issue tracking
class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.String(20), unique=True, nullable=True)  # Auto-generated
    subject = db.Column(db.String(200), nullable=True)
    message = db.Column(db.Text, nullable=False)
    user_email = db.Column(db.String(120), nullable=False)
    status = db.Column(db.String(50), default="Pending")  # Pending, Resolved, Closed, etc.
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Feedback {self.ticket_id or self.id} - {self.status}>"

# Auto-generate ticket_id after insert (e.g., FB-1001, FB-1002)
@event.listens_for(Feedback, 'after_insert')
def generate_ticket_id(mapper, connection, target):
    new_ticket_id = f"FB-{1000 + target.id}"
    connection.execute(
        Feedback.__table__.update()
        .where(Feedback.id == target.id)
        .values(ticket_id=new_ticket_id)
    )
