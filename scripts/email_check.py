#!/usr/bin/env python3
"""Antigravity's email checker."""

import imaplib
import ssl
import json
import email
from email.header import decode_header
import os

# Credentials from environment or file
def get_credentials():
    cred_file = os.environ.get('ANTIGRAVITY_CREDENTIALS', '.secrets/email.json')
    with open(cred_file) as f:
        return json.load(f)

def check_inbox(limit=5, unread_only=False):
    """Check inbox and return recent emails."""
    config = get_credentials()
    
    EMAIL = config['email']
    PASSWORD = config['app_password'].replace(' ', '')
    
    context = ssl.create_default_context()
    mail = imaplib.IMAP4_SSL('imap.gmail.com', 993, ssl_context=context)
    mail.login(EMAIL, PASSWORD)
    mail.select('inbox')
    
    if unread_only:
        status, messages = mail.search(None, 'UNSEEN')
    else:
        status, messages = mail.search(None, 'ALL')
    
    email_ids = messages[0].split()
    recent = email_ids[-limit:] if len(email_ids) > limit else email_ids
    
    results = []
    for eid in reversed(recent):
        status, msg_data = mail.fetch(eid, '(RFC822)')
        for response_part in msg_data:
            if isinstance(response_part, tuple):
                msg = email.message_from_bytes(response_part[1])
                
                subject, encoding = decode_header(msg['Subject'])[0]
                if isinstance(subject, bytes):
                    subject = subject.decode(encoding or 'utf-8')
                
                from_, encoding = decode_header(msg.get('From'))[0]
                if isinstance(from_, bytes):
                    from_ = from_.decode(encoding or 'utf-8')
                
                results.append({
                    'from': from_,
                    'subject': subject,
                    'date': msg['Date']
                })
    
    mail.logout()
    return results

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--unread', action='store_true')
    parser.add_argument('--limit', type=int, default=5)
    args = parser.parse_args()
    
    emails = check_inbox(limit=args.limit, unread_only=args.unread)
    
    if not emails:
        print("📭 No emails found")
    else:
        for i, e in enumerate(emails, 1):
            print(f"\n{i}. {e['subject']}")
            print(f"   From: {e['from']}")
            print(f"   Date: {e['date']}")
