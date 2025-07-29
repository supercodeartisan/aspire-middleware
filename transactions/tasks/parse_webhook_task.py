# region				-----External Imports-----
import typing
import logging
from celery import shared_task
from django.db import transaction
from website.celery import app as celery_app
# endregion

# region				-----Internal Imports-----
from ..models import RawVegaWebhook
from ..api.backend.restful import schemas

# endregion

# region			  -----Supporting Variables-----
logger = logging.getLogger(__name__)
# endregion

@shared_task(
    name="parse_vega_webhook",
    bind=True,
    queue="vega_transaction_transfer"
)
def parse_vega_webhook(
    self,
    webhook_id: int
):
    try:
        with transaction.atomic():
            raw_webhook = (
                RawVegaWebhook.objects
                .select_for_update()
                .get(pk=webhook_id)
            )

            raw_webhook.celery_task_uuid = self.request.id
            
            raw_webhook.save(
                update_fields=["celery_task_uuid"]
            )

            body = raw_webhook.request_body

            events_data = body if isinstance(body, list) else body.get(
                "events_data", []
            )

            for event_data in events_data:
                celery_app.send_task(
                    name="save_vega_event_to_database",
                    kwargs={
                        "event_data": event_data.get("source_data", event_data),
                    }
                )

    except RawVegaWebhook.DoesNotExist:
        logger.error(f"RawVegaWebhook #{webhook_id} does not exist")
    except Exception as exc:
        logger.exception(f"Error in parse_vega_webhook: {exc}")
