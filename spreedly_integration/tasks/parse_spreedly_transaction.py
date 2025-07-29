# region				-----External Imports-----
from celery import shared_task
from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction
import logging
# endregion

# region				-----Internal Imports-----
from .. import models as transaction_models
from .services.spreedly_transaction_service import SpreedlyTransactionService
from ..api.backend.restful import schemas

# endregion

# region				-----Supporting Variables-----
logger = logging.getLogger(__name__)
# endregion


# region				-----Celery Tasks-----
@shared_task(bind=True)
def parse_spreedly_transaction(
    self,
    transaction_id: int
):
    try:
        with transaction.atomic():
            spreedly_raw_transaction = (
                transaction_models.RawTransaction.objects
                .select_for_update()
                .get(pk=transaction_id)
            )

            spreedly_raw_transaction.celery_task_uuid = self.request.id

            spreedly_raw_transaction.save(
                update_fields=["celery_task_uuid"]
            )

            raw_spreedly_transaction = spreedly_raw_transaction.request_body

            spreedly_transaction_service = SpreedlyTransactionService(
                raw_transaction_body=raw_spreedly_transaction
            )

            detailed_spreedly_transaction = spreedly_transaction_service.get_detailed_transaction()

            transaction_models.Transaction.objects.create(
                detailed_transaction_data=detailed_spreedly_transaction.model_dump(),
                raw=spreedly_raw_transaction,
            )

    except transaction_models.RawTransaction.DoesNotExist:
        logger.error(f"Transaction with UUID '{transaction_id}' not found")
    except Exception as exc:
        logger.exception(f"Error in parse_spreedly_transaction: {exc}")
# endregion
