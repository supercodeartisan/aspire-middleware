# region				-----External Imports-----
import celery
import time
import typing
import traceback
from celery.utils.log import get_task_logger
from contextlib import contextmanager
from django.core.cache import cache
from hashlib import md5
from website.celery import app as celery_app
# endregion

# region				-----Internal Imports-----
from .. import choices
from .. import models as transaction_models
from .. api.backend.restful import schemas
from alert import models as alert_models
from campaign import models as campaign_models
from contacts import models as contact_models
from distribution import models as distribution_models
from product import models as product_models
# endregion

# region			  -----Supporting Variables-----
logger = get_task_logger(__name__)

LOCK_EXPIRE = 60 * 10  # Lock expires in 10 minutes
# endregion


@contextmanager
def memcache_lock(lock_id, oid):
    timeout_at = time.monotonic() + LOCK_EXPIRE - 3
    status = cache.add(lock_id, oid, LOCK_EXPIRE)
    try:
        yield status
    finally:
        if time.monotonic() < timeout_at and status:
            cache.delete(lock_id)


@celery.shared_task(
    name="save_vega_event_to_database",
    acks_late=True,
    bind=True,

)
def save_vega_event_to_database(
    self: celery.Task,
    event_data: typing.Dict,
) -> None:
    event_scheme = schemas.EventScheme(**event_data)

    lock_id = md5(str(event_scheme.vega_id).encode('utf-8'))

    with memcache_lock(lock_id, self.app.oid) as acquired:
        if not acquired:
            logger.debug(f"Event was created by another worker {event_scheme.vega_id}")
            return

    # Create event to save initial data before process all related data
    if transaction_models.Event.objects.filter(vega_id=event_scheme.vega_id).exists():
        logger.debug(f"Event already exists {event_scheme.vega_id}")
        return

    event = transaction_models.Event.objects.create(
        **event_scheme.model_dump(exclude=event_scheme.relations),
        celery_task_id=self.request.id
    )

    # Create or update transaction
    if event_scheme.event_type == choices.EventType.INSERT:
        try:
            transaction = transaction_models.Transaction.objects.create(
                **event_scheme.transaction.model_dump(
                    exclude=event_scheme.transaction.relations
                )
            )
        except Exception as ex:
            logger.debug(f"Error while creating transaction {event_scheme.vega_id}")

            alert = alert_models.Alert.objects.create(
                details="".join(traceback.TracebackException.from_exception(ex).format())
            )

            event.alert = alert
            event.status = choices.EventStatus.ERROR
            event.save()

            raise ex
    elif event_scheme.event_type == choices.EventType.UPDATE:
        # Update transaction in case event type is update
        try:
            transaction = transaction_models.Transaction.objects.get(
                vega_id=event_scheme.transaction.vega_id
            )
        except transaction_models.Transaction.DoesNotExist:
            logger.debug(f"Event type was {choices.EventType.UPDATE}, but no transactions in database {event_scheme.vega_id}")
            
            alert = alert_models.Alert.objects.create(
                details=f"No transaction with id {event_scheme.transaction.vega_id}, but event type Update"
            )

            event.alert = alert
            event.status = choices.EventStatus.ERROR
            event.save()

            raise ex
        
        for key, value in event_scheme.transaction.model_fields.items():
            if not key in event_scheme.transaction.relations:
                setattr(transaction, key, getattr(event_scheme, value))

        transaction.save()
    else:
        alert = alert_models.Alert.objects.create(
            details=f"{event_scheme.vega_id} Unknown event type: '{event_scheme.event_type}'"
        )

        event.alert = alert
        event.status = choices.EventStatus.ERROR
        event.save()

        raise AttributeError(f"{event_scheme.vega_id} Unknown event type: '{event_scheme.event_type}'")
    
    event.transaction = transaction
    event.save()

    # Create Distributions

    for distribution_scheme in event_scheme.transaction.distributions:
        distribution_update_data = {}

        if distribution_scheme.product:
            product, _ = product_models.Product.objects.update_or_create(
                **distribution_scheme.product.model_dump()
            )

            distribution_update_data["product_id"] = product.id
        
        payment_type, _ = transaction_models.PaymentType.objects.update_or_create(
            **distribution_scheme.payment_type.model_dump()
        )

        owner, _ = contact_models.Owner.objects.update_or_create(
            **distribution_scheme.owner.model_dump()
        )

        general_ledger, _ = distribution_models.GeneralLedger.objects.update_or_create(
            **distribution_scheme.general_ledger.model_dump()
        )

        campaign, _ = campaign_models.Campaign.objects.update_or_create(
            **distribution_scheme.campaign.model_dump()
        )

        distribution_update_data.update({
            **distribution_scheme.model_dump(
                exclude=distribution_scheme.relations
            ),
            "transaction_id": transaction.id,
            "payment_type_id": payment_type.id,
            "owner_id": owner.id,
            "general_ledger_id": general_ledger.id,
            "campaign_id": campaign.id
        })

        try:
            distribution = distribution_models.Distribution.objects.get(vega_id=distribution_scheme.vega_id)

            for key, value in distribution_update_data.items():
                setattr(distribution, key, value)

            distribution.save()

        except distribution_models.Distribution.DoesNotExist:
            distribution_models.Distribution.objects.create(
                **distribution_update_data
            )

    # Create Related tables

    for attribute_scheme in event_scheme.transaction.attributes:
        attribute, created = transaction_models.TransactionAttribute.objects.update_or_create(
            **attribute_scheme.model_dump()
        )

        if created:
            transaction.attributes.add(attribute)

    contact, _ = contact_models.Contact.objects.update_or_create(
        **event_scheme.transaction.contact.model_dump()
    )
        
    transaction_status, _ = transaction_models.TransactionStatus.objects.update_or_create(
        **event_scheme.transaction.status.model_dump()
    )

    owner, _ = contact_models.Owner.objects.update_or_create(
        **event_scheme.transaction.owner.model_dump()
    )

    if event_scheme.transaction.membership:
        membership, _ = distribution_models.Membership.objects.update_or_create(
            **event_scheme.transaction.membership.model_dump()
        )

        transaction.membership = membership

    if event_scheme.transaction.gifter:
        gifter, _ = contact_models.Gifter.objects.update_or_create(
            **event_scheme.transaction.gifter.model_dump()
        )

        transaction.gifter = gifter

    if event_scheme.transaction.supporter:
        supporter, _ = contact_models.Supporter.objects.update_or_create(
            **event_scheme.transaction.supporter.model_dump()
        )

        transaction.supporter = supporter

    if event_scheme.transaction.team:
        team, _ = contact_models.Team.objects.update_or_create(
            **event_scheme.transaction.team.model_dump()
        )

        transaction.team = team

    if event_scheme.transaction.pledge:
        pledge, _ = transaction_models.Pledge.objects.update_or_create(
            **event_scheme.transaction.pledge.model_dump()
        )

        transaction.pledge = pledge

    if event_scheme.transaction.recurring_payment:
        recurring_payment, _ = transaction_models.RecurringPayment.objects.update_or_create(
            **event_scheme.transaction.recurring_payment.model_dump()
        )
        
        transaction.recurring_payment = recurring_payment

    transaction.contact = contact
    transaction.owner = owner
    transaction.status = transaction_status
    transaction.save()

    event.status = choices.EventStatus.PARSED
    event.save()