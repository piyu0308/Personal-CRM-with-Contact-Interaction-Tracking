import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_email(to_emails, subject, body, sender_email, password):
    """
    Send email to one or multiple recipients.
    :param to_emails: str or list of str (recipients)
    :param subject: subject of email
    :param body: body text of email
    :param sender_email: your gmail id
    :param password: your gmail app password
    """
    if isinstance(to_emails, str):
        to_emails = [to_emails]  # convert single to list

    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = ", ".join(to_emails)
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, password)
            server.sendmail(sender_email, to_emails, msg.as_string())
        print(f"✅ Email sent to {to_emails}")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
