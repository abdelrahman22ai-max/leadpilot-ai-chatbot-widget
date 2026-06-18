import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def send_lead_notification(lead_data: dict):
    """Sends a notification when a new lead is captured.
    
    If SMTP env variables are set, it sends an email.
    Otherwise, it logs the lead information to the console in a highlighted block.
    """
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = os.getenv("SMTP_PORT")
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    smtp_to = os.getenv("SMTP_TO_EMAIL")

    # Format the lead content
    lead_summary = f"""
============================================================
              ✉️ NEW LEAD CAPTURED ✉️
============================================================
Business ID:    {lead_data.get('business_id')}
Lead ID:        {lead_data.get('id', 'N/A')}
Name:           {lead_data.get('name')}
Contact:        {lead_data.get('email_or_phone')}
Service:        {lead_data.get('service_needed')}
Message:        {lead_data.get('message')}
Timestamp:      {lead_data.get('created_at')}
============================================================
"""

    # Print to console as the fallback/default local behavior
    print(lead_summary)

    # Check if SMTP configuration is available
    if all([smtp_host, smtp_port, smtp_username, smtp_password, smtp_to]):
        try:
            port = int(smtp_port)
            # Create message container
            msg = MIMEMultipart()
            msg['From'] = smtp_username
            msg['To'] = smtp_to
            msg['Subject'] = f"LeadPilot AI: New Lead for {lead_data.get('business_id')} - {lead_data.get('name')}"

            # Email body
            body = f"""
Hello,

You have captured a new lead via LeadPilot AI.

Details:
-----------------------------------------
Name:           {lead_data.get('name')}
Contact Info:   {lead_data.get('email_or_phone')}
Service:        {lead_data.get('service_needed')}
Message:        {lead_data.get('message')}
Business:       {lead_data.get('business_id')}
Lead ID:        {lead_data.get('id')}
Captured At:    {lead_data.get('created_at')}
-----------------------------------------

Best regards,
LeadPilot AI
"""
            msg.attach(MIMEText(body, 'plain'))

            # Send the email via SMTP (using TLS)
            server = smtplib.SMTP(smtp_host, port)
            server.starttls()
            server.login(smtp_username, smtp_password)
            server.sendmail(smtp_username, smtp_to, msg.as_string())
            server.quit()
            print(f"SMTP: Successfully sent lead notification email to {smtp_to}")
        except Exception as e:
            print(f"SMTP WARNING: Failed to send email via SMTP ({e}). Local execution is unaffected.")
    else:
        print("Notification: SMTP settings not configured. Lead printed above.")
