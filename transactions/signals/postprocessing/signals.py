# region				-----External Imports-----
from django import dispatch
from django.db.models import signals
import logging
import uuid
# endregion

# region				-----Internal Imports-----
from ... import models
from ... import tasks
# endregion

# region			  -----Supporting Variables-----
logger = logging.getLogger(__name__)
# endregion

# region			  -----Signals-----

@dispatch.receiver(
    signal=signals.post_save,
    sender=models.RawVegaWebhook
)
def post_save_vega_transaction(
    sender,
    instance,
    created,
    **kwargs
):
    if created:
        if not instance.celery_task_uuid:
            tasks.parse_vega_webhook.delay(
                instance.id
            )
# endregion
