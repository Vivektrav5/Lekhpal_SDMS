import os
import pytesseract
from flask import Blueprint, request, redirect, url_for, flash, render_template
from werkzeug.utils import secure_filename
from app.models import Document
from app import db
from datetime import datetime
import docx
import pandas as pd
from PIL import Image
import fitz  # PyMuPDF

upload_bp = Blueprint('upload', __name__, template_folder='../templates')

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'csv', 'xlsx', 'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@upload_bp.route('/upload', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        
        file = request.files['file']

        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join('app/uploads', filename)
            file.save(filepath)

            file_ext = filename.rsplit('.', 1)[1].lower()
            text = extract_text(filepath, file_ext)

            new_doc = Document(
                filename=filename,
                filetype=file_ext,
                size=os.path.getsize(filepath),
                content=text
            )
            db.session.add(new_doc)
            db.session.commit()

            flash('File uploaded and processed successfully')
            return redirect(url_for('upload.upload_file'))

    return render_template('upload.html')

def extract_text(filepath, file_ext):
    try:
        if file_ext in ['png', 'jpg', 'jpeg']:
            return pytesseract.image_to_string(Image.open(filepath))
        elif file_ext == 'pdf':
            doc = fitz.open(filepath)
            return "\n".join(page.get_text() for page in doc)
        elif file_ext == 'docx':
            doc = docx.Document(filepath)
            return "\n".join(p.text for p in doc.paragraphs)
        elif file_ext in ['csv', 'xlsx']:
            df = pd.read_excel(filepath) if file_ext == 'xlsx' else pd.read_csv(filepath)
            return df.to_string(index=False)
        else:
            return "Unsupported file type"
    except Exception as e:
        return f"OCR failed: {str(e)}"
