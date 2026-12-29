from celery import shared_task
from django.utils import timezone
from .models import Event

@shared_task
def process_event(event_id):
    # Receipt processing is intentionally local; never execute or forward payload content.
    return Event.objects.filter(pk=event_id, state="pending").update(state="processed", processed_at=timezone.now())
