# region				-----External Imports-----
import pytest
from datetime import datetime
# endregion

# region				-----Internal Imports-----
from transactions.models import (
    Event, Transaction, TransactionStatus, TransactionAttribute,
)
from transactions.api.backend.restful.schemas import EventScheme, TransactionScheme


# endregion

# region			  -----Tests-----

@pytest.mark.django_db
def test_transaction_creation(events_data):
    # region              -----Setup-----
    transaction_data = events_data[0]
    transaction_scheme = TransactionScheme(**transaction_data)
    status_data = transaction_scheme.status
    status = TransactionStatus.objects.create(
        vega_id=status_data.vega_id,
        name=status_data.name
    )
    # endregion

    # region              -----Execution-----
    transaction = Transaction.objects.create(
        vega_id=transaction_scheme.vega_id,
        client_name=transaction_scheme.client_name,
        amount=transaction_scheme.amount,
        email=transaction_scheme.email,
        in_memory=transaction_scheme.in_memory,
        in_pledge=transaction_scheme.in_pledge,
        is_invoice=transaction_scheme.is_invoice,
        is_successful=transaction_scheme.is_successful,
        is_supported_led=transaction_scheme.is_supported_led,
        payment_date=transaction_scheme.payment_date,
        status=status,
    )
    # endregion

    # region              -----Assertions-----
    assert Transaction.objects.count() == 1
    assert transaction.client_name == transaction_scheme.client_name
    # endregion


@pytest.mark.django_db
def test_event_creation(events_data):
    # region              -----Setup-----
    event_data = events_data[0]
    event_scheme = EventScheme(**event_data)
    transaction_scheme = event_scheme.transaction
    status_data = transaction_scheme.status
    status = TransactionStatus.objects.create(
        vega_id=status_data.vega_id,
        name=status_data.name
    )
    transaction = Transaction.objects.create(
        vega_id=transaction_scheme.vega_id,
        client_name=transaction_scheme.client_name,
        amount=transaction_scheme.amount,
        email=transaction_scheme.email,
        in_memory=transaction_scheme.in_memory,
        in_pledge=transaction_scheme.in_pledge,
        is_invoice=transaction_scheme.is_invoice,
        is_successful=transaction_scheme.is_successful,
        is_supported_led=transaction_scheme.is_supported_led,
        payment_date=transaction_scheme.payment_date,
        status=status,
    )
    # endregion

    # region              -----Execution-----
    event = Event.objects.create(
        vega_id=event_scheme.vega_id,
        event_type=event_scheme.event_type,
        status=event_scheme.status,
        source_data=event_scheme.source_data,
        transaction=transaction
    )
    # endregion

    # region              -----Assertions-----
    assert Event.objects.count() == 1
    assert event.transaction == transaction
    # endregion


@pytest.mark.django_db
def test_transaction_status_relationship(events_data):
    # region              -----Setup-----
    transaction_data = events_data[0]
    transaction_scheme = TransactionScheme(**transaction_data)
    status_data = transaction_scheme.status
    status = TransactionStatus.objects.create(
        vega_id=status_data.vega_id,
        name=status_data.name
    )
    # endregion

    # region              -----Execution-----
    transaction = Transaction.objects.create(
        vega_id=transaction_scheme.vega_id,
        client_name=transaction_scheme.client_name,
        amount=transaction_scheme.amount,
        email=transaction_scheme.email,
        in_memory=transaction_scheme.in_memory,
        in_pledge=transaction_scheme.in_pledge,
        is_invoice=transaction_scheme.is_invoice,
        is_successful=transaction_scheme.is_successful,
        is_supported_led=transaction_scheme.is_supported_led,
        payment_date=transaction_scheme.payment_date,
        status=status,
    )
    # endregion

    # region              -----Assertions-----
    assert transaction.status == status
    # endregion


@pytest.mark.django_db
def test_transaction_attributes_relationship(events_data):
    # region              -----Setup-----
    transaction_data = events_data[0]
    transaction_scheme = TransactionScheme(**transaction_data)
    transaction = Transaction.objects.create(
        vega_id=transaction_scheme.vega_id,
        client_name=transaction_scheme.client_name,
        amount=transaction_scheme.amount,
        email=transaction_scheme.email,
        in_memory=transaction_scheme.in_memory,
        in_pledge=transaction_scheme.in_pledge,
        is_invoice=transaction_scheme.is_invoice,
        is_successful=transaction_scheme.is_successful,
        is_supported_led=transaction_scheme.is_supported_led,
        payment_date=transaction_scheme.payment_date,
    )
    # endregion

    # region              -----Execution-----
    for attr_scheme in transaction_scheme.attributes:
        attribute = TransactionAttribute.objects.create(
            vega_id=attr_scheme.vega_id,
            attribute_id=attr_scheme.attribute_id,
            active_flag=attr_scheme.active_flag,
            value=attr_scheme.value
        )
        transaction.attributes.add(attribute)
    # endregion

    # region              -----Assertions-----
    assert transaction.attributes.count() == len(transaction_scheme.attributes)
    # endregion


def test_transaction_scheme_parsing(events_data):
    # region              -----Setup-----
    transaction_data = events_data[0]
    # endregion

    # region              -----Execution-----
    transaction_scheme = TransactionScheme(**transaction_data)
    # endregion

    # region              -----Assertions-----
    assert transaction_scheme.vega_id == transaction_data["TransactionID"]
    assert transaction_scheme.client_name == transaction_data["ClientName"]
    assert transaction_scheme.amount == transaction_data["PayAmount"]
    assert transaction_scheme.status.vega_id == transaction_data["StatusID"]
    assert len(transaction_scheme.attributes) == len(
        transaction_data["Attributes"])
    # endregion


def test_event_scheme_parsing(events_data):
    # region              -----Setup-----
    event_data = events_data[0]
    # endregion

    # region              -----Execution-----
    event_scheme = EventScheme(**event_data)
    # endregion

    # region              -----Assertions-----
    assert event_scheme.vega_id == event_data["EntityID"]
    assert event_scheme.event_type == event_data["EventType"]
    assert event_scheme.transaction.vega_id == event_data["TransactionID"]
    # endregion

# endregion