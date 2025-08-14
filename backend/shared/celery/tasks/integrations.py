from ..celery_app import celery_app


@celery_app.task(name="integrations.forward")
def forward_payload(target: str, payload: dict) -> dict:
    # Placeholder for HTTP forwarding or MQ publishing
    return {"target": target, "status": "queued"}


