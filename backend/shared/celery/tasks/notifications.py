from ..celery_app import celery_app


@celery_app.task(name="notifications.email.send")
def send_email_notification(template: str, to: list, context: dict) -> dict:
    # Placeholder for email sending via shared email service
    return {"template": template, "to": to, "status": "queued"}


