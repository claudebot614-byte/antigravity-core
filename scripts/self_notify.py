#!/usr/bin/env python3
"""Antigravity's self-notification system."""

import smtplib
import ssl
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os

def get_credentials():
    cred_file = os.environ.get('ANTIGRAVITY_CREDENTIALS', '.secrets/email.json')
    with open(cred_file) as f:
        return json.load(f)

def notify(subject, body, label=None):
    """Send myself a notification email."""
    config = get_credentials()
    EMAIL = config['email']
    PASSWORD = config['app_password'].replace(' ', '')
    
    msg = MIMEMultipart()
    msg['From'] = EMAIL
    msg['To'] = EMAIL
    msg['Subject'] = f"[Antigravity] {subject}"

    timestamp = datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')
    full_body = f"""
{body}

---
Sent: {timestamp}
From: Antigravity 🌌
"""
    if label:
        full_body += f"Label: {label}\n"

    msg.attach(MIMEText(full_body, 'plain'))

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context) as server:
        server.login(EMAIL, PASSWORD)
        server.send_message(msg)

    return True

if __name__ == '__main__':
    import sys
    if len(sys.argv) < 3:
        print("Usage: self_notify.py <subject> <body> [label]")
        sys.exit(1)

    subject = sys.argv[1]
    body = sys.argv[2]
    label = sys.argv[3] if len(sys.argv) > 3 else None

    notify(subject, body, label)
    print(f"✅ Notification sent: {subject}")
