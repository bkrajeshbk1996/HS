"""
Email notification service for NEW UST Platform
"""
import asyncio
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import List, Optional, Dict, Any
from jinja2 import Environment, FileSystemLoader, Template
import structlog
from pathlib import Path
import os

logger = structlog.get_logger()

class EmailService:
    """Email service with template support and async sending"""
    
    def __init__(self,
                 smtp_host: str,
                 smtp_port: int = 587,
                 username: Optional[str] = None,
                 password: Optional[str] = None,
                 use_tls: bool = True,
                 template_dir: str = "templates/emails"):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.use_tls = use_tls
        
        # Setup Jinja2 environment for templates
        template_path = Path(__file__).parent / template_dir
        self.env = Environment(
            loader=FileSystemLoader(template_path),
            autoescape=True
        )
    
    async def send_email(self,
                        to_emails: List[str],
                        subject: str,
                        html_content: str,
                        text_content: Optional[str] = None,
                        from_email: Optional[str] = None,
                        cc_emails: Optional[List[str]] = None,
                        bcc_emails: Optional[List[str]] = None,
                        attachments: Optional[List[Dict[str, Any]]] = None) -> bool:
        """Send email with HTML and optional text content"""
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = from_email or self.username
            msg['To'] = ', '.join(to_emails)
            
            if cc_emails:
                msg['Cc'] = ', '.join(cc_emails)
            
            # Add text and HTML parts
            if text_content:
                text_part = MIMEText(text_content, 'plain', 'utf-8')
                msg.attach(text_part)
            
            html_part = MIMEText(html_content, 'html', 'utf-8')
            msg.attach(html_part)
            
            # Add attachments
            if attachments:
                for attachment in attachments:
                    self._add_attachment(msg, attachment)
            
            # Prepare recipient list
            recipients = to_emails.copy()
            if cc_emails:
                recipients.extend(cc_emails)
            if bcc_emails:
                recipients.extend(bcc_emails)
            
            # Send email
            await self._send_smtp(msg, recipients)
            
            logger.info("Email sent successfully",
                       to=to_emails,
                       subject=subject,
                       smtp_host=self.smtp_host)
            
            return True
            
        except Exception as e:
            logger.error("Failed to send email",
                        error=str(e),
                        to=to_emails,
                        subject=subject)
            return False
    
    async def send_template_email(self,
                                 to_emails: List[str],
                                 template_name: str,
                                 context: Dict[str, Any],
                                 subject: Optional[str] = None,
                                 from_email: Optional[str] = None,
                                 cc_emails: Optional[List[str]] = None,
                                 bcc_emails: Optional[List[str]] = None) -> bool:
        """Send email using Jinja2 template"""
        try:
            # Load template
            template = self.env.get_template(f"{template_name}.html")
            html_content = template.render(**context)
            
            # Load text template if exists
            text_content = None
            try:
                text_template = self.env.get_template(f"{template_name}.txt")
                text_content = text_template.render(**context)
            except:
                pass  # Text template is optional
            
            # Use subject from context if not provided
            email_subject = subject or context.get('subject', 'Notification')
            
            return await self.send_email(
                to_emails=to_emails,
                subject=email_subject,
                html_content=html_content,
                text_content=text_content,
                from_email=from_email,
                cc_emails=cc_emails,
                bcc_emails=bcc_emails
            )
            
        except Exception as e:
            logger.error("Failed to send template email",
                        error=str(e),
                        template=template_name,
                        to=to_emails)
            return False
    
    def _add_attachment(self, msg: MIMEMultipart, attachment: Dict[str, Any]):
        """Add attachment to email message"""
        try:
            part = MIMEBase('application', 'octet-stream')
            
            if 'content' in attachment:
                # Attachment content provided directly
                part.set_payload(attachment['content'])
            elif 'file_path' in attachment:
                # Read from file path
                with open(attachment['file_path'], 'rb') as f:
                    part.set_payload(f.read())
            else:
                logger.warning("Invalid attachment format", attachment=attachment)
                return
            
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {attachment.get("filename", "attachment")}'
            )
            msg.attach(part)
            
        except Exception as e:
            logger.error("Failed to add attachment", error=str(e))
    
    async def _send_smtp(self, msg: MIMEMultipart, recipients: List[str]):
        """Send email via SMTP"""
        smtp = aiosmtplib.SMTP(hostname=self.smtp_host, port=self.smtp_port)
        
        try:
            await smtp.connect()
            
            if self.use_tls:
                await smtp.starttls()
            
            if self.username and self.password:
                await smtp.login(self.username, self.password)
            
            await smtp.send_message(msg, recipients=recipients)
            
        finally:
            await smtp.quit()

class NotificationTemplates:
    """Predefined notification templates"""
    
    # Demand notifications
    DEMAND_CREATED = "demand_created"
    DEMAND_UPDATED = "demand_updated"
    DEMAND_FILLED = "demand_filled"
    DEMAND_CANCELLED = "demand_cancelled"
    
    # Interview notifications
    INTERVIEW_SCHEDULED = "interview_scheduled"
    INTERVIEW_REMINDER = "interview_reminder"
    INTERVIEW_CANCELLED = "interview_cancelled"
    INTERVIEW_COMPLETED = "interview_completed"
    
    # Allocation notifications
    ALLOCATION_APPROVED = "allocation_approved"
    ALLOCATION_REJECTED = "allocation_rejected"
    ALLOCATION_UPDATED = "allocation_updated"
    
    # System notifications
    SYSTEM_MAINTENANCE = "system_maintenance"
    SYSTEM_ALERT = "system_alert"
    PASSWORD_RESET = "password_reset"
    ACCOUNT_LOCKED = "account_locked"
    
    # Report notifications
    REPORT_GENERATED = "report_generated"
    REPORT_FAILED = "report_failed"

class NotificationService:
    """High-level notification service"""
    
    def __init__(self, email_service: EmailService):
        self.email_service = email_service
    
    async def send_demand_notification(self,
                                     notification_type: str,
                                     demand_data: Dict[str, Any],
                                     recipients: List[str],
                                     additional_context: Optional[Dict[str, Any]] = None):
        """Send demand-related notification"""
        context = {
            'demand': demand_data,
            'platform_name': 'NEW UST Platform',
            'support_email': 'support@newust.com',
            **(additional_context or {})
        }
        
        subject_map = {
            NotificationTemplates.DEMAND_CREATED: f"New Demand Created: {demand_data.get('title', 'N/A')}",
            NotificationTemplates.DEMAND_UPDATED: f"Demand Updated: {demand_data.get('title', 'N/A')}",
            NotificationTemplates.DEMAND_FILLED: f"Demand Filled: {demand_data.get('title', 'N/A')}",
            NotificationTemplates.DEMAND_CANCELLED: f"Demand Cancelled: {demand_data.get('title', 'N/A')}"
        }
        
        subject = subject_map.get(notification_type, "Demand Notification")
        context['subject'] = subject
        
        return await self.email_service.send_template_email(
            to_emails=recipients,
            template_name=notification_type,
            context=context,
            subject=subject
        )
    
    async def send_interview_notification(self,
                                        notification_type: str,
                                        interview_data: Dict[str, Any],
                                        recipients: List[str],
                                        additional_context: Optional[Dict[str, Any]] = None):
        """Send interview-related notification"""
        context = {
            'interview': interview_data,
            'platform_name': 'NEW UST Platform',
            'support_email': 'support@newust.com',
            **(additional_context or {})
        }
        
        subject_map = {
            NotificationTemplates.INTERVIEW_SCHEDULED: f"Interview Scheduled - {interview_data.get('demand_title', 'N/A')}",
            NotificationTemplates.INTERVIEW_REMINDER: f"Interview Reminder - {interview_data.get('demand_title', 'N/A')}",
            NotificationTemplates.INTERVIEW_CANCELLED: f"Interview Cancelled - {interview_data.get('demand_title', 'N/A')}",
            NotificationTemplates.INTERVIEW_COMPLETED: f"Interview Completed - {interview_data.get('demand_title', 'N/A')}"
        }
        
        subject = subject_map.get(notification_type, "Interview Notification")
        context['subject'] = subject
        
        return await self.email_service.send_template_email(
            to_emails=recipients,
            template_name=notification_type,
            context=context,
            subject=subject
        )
    
    async def send_system_notification(self,
                                     notification_type: str,
                                     system_data: Dict[str, Any],
                                     recipients: List[str],
                                     severity: str = "info"):
        """Send system-related notification"""
        context = {
            'system': system_data,
            'severity': severity,
            'platform_name': 'NEW UST Platform',
            'support_email': 'support@newust.com',
            'timestamp': system_data.get('timestamp', 'N/A')
        }
        
        severity_prefix = {
            "critical": "🚨 CRITICAL",
            "warning": "⚠️ WARNING",
            "info": "ℹ️ INFO"
        }
        
        prefix = severity_prefix.get(severity, "")
        subject = f"{prefix} {system_data.get('title', 'System Notification')}"
        context['subject'] = subject
        
        return await self.email_service.send_template_email(
            to_emails=recipients,
            template_name=notification_type,
            context=context,
            subject=subject
        )
    
    async def send_report_notification(self,
                                     report_data: Dict[str, Any],
                                     recipients: List[str],
                                     success: bool = True):
        """Send report generation notification"""
        notification_type = NotificationTemplates.REPORT_GENERATED if success else NotificationTemplates.REPORT_FAILED
        
        context = {
            'report': report_data,
            'success': success,
            'platform_name': 'NEW UST Platform',
            'support_email': 'support@newust.com'
        }
        
        status = "Generated" if success else "Failed"
        subject = f"Report {status}: {report_data.get('name', 'N/A')}"
        context['subject'] = subject
        
        # Add report file as attachment if successful
        attachments = None
        if success and report_data.get('file_path'):
            attachments = [{
                'file_path': report_data['file_path'],
                'filename': report_data.get('filename', 'report.pdf')
            }]
        
        return await self.email_service.send_template_email(
            to_emails=recipients,
            template_name=notification_type,
            context=context,
            subject=subject
        )

class SMSService:
    """SMS notification service using Twilio"""
    
    def __init__(self, account_sid: str, auth_token: str, from_number: str):
        try:
            from twilio.rest import Client
            self.client = Client(account_sid, auth_token)
            self.from_number = from_number
        except ImportError:
            logger.warning("Twilio not installed. SMS service will not work.")
            self.client = None
    
    async def send_sms(self, to_number: str, message: str) -> bool:
        """Send SMS message"""
        if not self.client:
            logger.error("Twilio client not initialized")
            return False
        
        try:
            message = self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=to_number
            )
            
            logger.info("SMS sent successfully",
                       to=to_number,
                       message_sid=message.sid)
            return True
            
        except Exception as e:
            logger.error("Failed to send SMS",
                        error=str(e),
                        to=to_number)
            return False
    
    async def send_critical_alert(self, to_numbers: List[str], alert_message: str):
        """Send critical alert via SMS to multiple numbers"""
        tasks = []
        for number in to_numbers:
            task = self.send_sms(number, f"🚨 CRITICAL ALERT: {alert_message}")
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        success_count = sum(1 for result in results if result is True)
        logger.info("Critical alert SMS batch sent",
                   total=len(to_numbers),
                   successful=success_count)
        
        return success_count

# Factory function for creating notification services
def create_notification_services(config: Dict[str, Any]) -> tuple:
    """Create email and SMS notification services"""
    
    # Email service
    email_service = EmailService(
        smtp_host=config['smtp_host'],
        smtp_port=config.get('smtp_port', 587),
        username=config.get('smtp_username'),
        password=config.get('smtp_password'),
        use_tls=config.get('smtp_use_tls', True)
    )
    
    notification_service = NotificationService(email_service)
    
    # SMS service (optional)
    sms_service = None
    if config.get('twilio_account_sid') and config.get('twilio_auth_token'):
        sms_service = SMSService(
            account_sid=config['twilio_account_sid'],
            auth_token=config['twilio_auth_token'],
            from_number=config['twilio_from_number']
        )
    
    return notification_service, sms_service
