import smtplib
from email.mime.text import MIMEText
from flask import url_for

def send_reset_email(to_email, token, smtp_settings):
    reset_link = url_for('auth.reset_password', token=token, _external=True)
    body = f"""
    Hi,

    Click the following link to reset your password:
    {reset_link}

    This link will expire in 1 hour.

    - LekhaPath SDMS Team
    """
    msg = MIMEText(body)
    msg['Subject'] = 'Password Reset Request'
    msg['From'] = smtp_settings["MAIL_DEFAULT_SENDER"]
    msg['To'] = to_email

    try:
        server = smtplib.SMTP(smtp_settings["MAIL_SERVER"], smtp_settings["MAIL_PORT"])
        server.starttls()
        server.login(smtp_settings["MAIL_USERNAME"], smtp_settings["MAIL_PASSWORD"])
        server.sendmail(msg['From'], [msg['To']], msg.as_string())
        server.quit()
    except Exception as e:
        print("Error sending email:", e)
