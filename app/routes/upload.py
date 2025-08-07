# app/routes/upload.py

from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
import os
from app import db
from app.models import Document, Upload
from flask_login import login_required, current_user
from datetime import datetime

upload_bp = Blueprint('upload', __name__, url_prefix='/upload')

UPLOAD_FOLDER = os.path.join('app', 'static', 'uploaded_files')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)  # Ensure the folder exists

@upload_bp.route('/', methods=['GET', 'POST'])
@login_required
def upload_file():
    if request.method == 'POST':
        file = request.files['file']
        if file:
            filename = secure_filename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)

            # Get file size (in bytes)
            filesize = os.path.getsize(filepath)

            # Save to Upload table (for storage stats)
            upload_entry = Upload(
                filename=filename,
                filepath=filepath,
                filesize=filesize,
                filetype=file.content_type,
                uploaded_by=current_user.email,
                timestamp=datetime.utcnow()
            )
            db.session.add(upload_entry)

            # Save to Document table (for OCR/NLP etc.)
            doc_entry = Document(
                filename=filename,
                filetype=file.content_type,
                size=filesize,
                content="",
                upload_date=datetime.utcnow()
            )
            db.session.add(doc_entry)

            db.session.commit()

            flash('File uploaded successfully.', 'success')
            return redirect(url_for('upload.upload_file'))
    
    return render_template('upload.html')
