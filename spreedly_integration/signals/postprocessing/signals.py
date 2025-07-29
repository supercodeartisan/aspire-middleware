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


@dispatch.receiver(
    signals.post_save,
    sender=models.RawTransaction
)
def post_save_spreedly_transaction(
    sender,
    instance,
    created,
    **kwargs
) -> None:
    if created:
        if not instance.celery_task_uuid:
            tasks.parse_spreedly_transaction.delay(
                instance.id
            )


@dispatch.receiver(
    signals.post_save,
    sender=models.Transaction
)
def post_save_vega_transaction(
    sender,
    instance,
    created,
    **kwargs
) -> None:
    if created:
        logger.info(f"Vega transaction created with ID {instance.pk}")
        tasks.send_transaction_to_vega.delay(instance.pk)
