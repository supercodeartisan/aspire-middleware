# region                -----External Imports-----
import pytest
from pydantic import ValidationError
from uuid import UUID
# endregion

# region                -----Internal Imports-----
from transactions.api.backend.restful.schemas.schemas import (
    DistributionScheme,
    OwnerScheme,
    TransactionScheme,
    EventScheme,
)


# endregion

# region                -----Tests-----

def test_owner_scheme_valid(events_data):
    # region              -----Setup-----
    valid_data = {'OwnerID': events_data[0]['OwnerID']}
    expected_uuid = events_data[0]['OwnerID']
    # endregion

    # region              -----Execution-----
    owner = OwnerScheme(**valid_data)
    # endregion

    # region              -----Assertions-----
    assert owner.vega_id == UUID(expected_uuid)
    # endregion


def test_transaction_scheme_valid(events_data):
    # region              -----Setup-----
    valid_transaction_data = events_data[0].copy()
    # endregion

    # region              -----Execution-----
    transaction = TransactionScheme(**valid_transaction_data)
    # endregion

    # region              -----Assertions-----
    assert transaction.vega_id == valid_transaction_data["TransactionID"]
    assert transaction.amount == valid_transaction_data["PayAmount"]
    assert transaction.owner.vega_id == UUID(valid_transaction_data["OwnerID"])
    assert transaction.contact.email == valid_transaction_data["Contact"][0][
        "Email"]
    # endregion


@pytest.mark.parametrize(
    "invalid_data",
    [
        {
            "TransactionID": None,  # Invalid TransactionID
            "ClientName": "Test Client",
            "PayAmount": 1000.0,
            "OwnerID": "59EA59FE-BD64-4AB8-A43D-FC000C14BF2C",
            "RecurringPaymentID": -1,
            "MembershipID": -1,
            "GiftFromID": -1,
            "SupporterID": -1,
            "TeamID": -1,
            "PledgeID": -1,
            "StatusID": 1072,
            "StatusDesc": "Posted",
            "Contact": [{}],
            "Attributes": [],
            "Distributions": [],
            "Email": False,
            "InMemory": False,
            "IsPledge": False,
            "IsInvoice": False,
            "IsSuccessful": True,
            "IsSupporterLed": False,
            "PayDate": "2024-10-20T19:20:00",
        },
        {
            "TransactionID": 42038,
            "ClientName": None,  # Invalid ClientName
            "PayAmount": 1000.0,
            "OwnerID": "59EA59FE-BD64-4AB8-A43D-FC000C14BF2C",
            "RecurringPaymentID": -1,
            "MembershipID": -1,
            "GiftFromID": -1,
            "SupporterID": -1,
            "TeamID": -1,
            "PledgeID": -1,
            "StatusID": 1072,
            "StatusDesc": "Posted",
            "Contact": [{}],
            "Attributes": [],
            "Distributions": [],
            "Email": False,
            "InMemory": False,
            "IsPledge": False,
            "IsInvoice": False,
            "IsSuccessful": True,
            "IsSupporterLed": False,
            "PayDate": "2024-10-20T19:20:00",
        },
        {
            "TransactionID": 42038,
            "ClientName": "Test Client",
            "PayAmount": "invalid",  # Invalid PayAmount
            "OwnerID": "59EA59FE-BD64-4AB8-A43D-FC000C14BF2C",
            "RecurringPaymentID": -1,
            "MembershipID": -1,
            "GiftFromID": -1,
            "SupporterID": -1,
            "TeamID": -1,
            "PledgeID": -1,
            "StatusID": 1072,
            "StatusDesc": "Posted",
            "Contact": [{}],
            "Attributes": [],
            "Distributions": [],
            "Email": False,
            "InMemory": False,
            "IsPledge": False,
            "IsInvoice": False,
            "IsSuccessful": True,
            "IsSupporterLed": False,
            "PayDate": "2024-10-20T19:20:00",
        },
    ],
)
def test_transaction_scheme_invalid(invalid_data):
    # region              -----Execution & Assertions-----
    with pytest.raises(ValidationError):
        TransactionScheme(**invalid_data)
    # endregion


def test_event_scheme_valid(events_data):
    # region              -----Setup-----
    valid_event_data = events_data[0].copy()
    # endregion

    # region              -----Execution-----
    event = EventScheme(**valid_event_data)
    # endregion

    # region              -----Assertions-----
    assert event.vega_id == valid_event_data["EntityID"]
    assert event.transaction.vega_id == valid_event_data["TransactionID"]
    assert event.status == "created"
    # endregion


@pytest.mark.parametrize(
    "invalid_data",
    [
        {
            "EventType": "Insert",
            "EntityID": None,  # Invalid EntityID
            "TransactionID": 42038,
            "OwnerID": "59EA59FE-BD64-4AB8-A43D-FC000C14BF2C",
            "RecurringPaymentID": -1,
            "MembershipID": -1,
            "GiftFromID": -1,
            "SupporterID": -1,
            "TeamID": -1,
            "PledgeID": -1,
            "StatusID": 1072,
            "StatusDesc": "Posted",
            "Contact": [{}],
            "Attributes": [],
            "Distributions": [],
            "Email": False,
            "InMemory": False,
            "IsPledge": False,
            "IsInvoice": False,
            "IsSuccessful": True,
            "IsSupporterLed": False,
            "PayDate": "2024-10-20T19:20:00",
        },
        {
            "EventType": "Insert",
            "EntityID": 5500,
            "TransactionID": None,  # Invalid TransactionID
            "OwnerID": "59EA59FE-BD64-4AB8-A43D-FC000C14BF2C",
            "RecurringPaymentID": -1,
            "MembershipID": -1,
            "GiftFromID": -1,
            "SupporterID": -1,
            "TeamID": -1,
            "PledgeID": -1,
            "StatusID": 1072,
            "StatusDesc": "Posted",
            "Contact": [{}],
            "Attributes": [],
            "Distributions": [],
            "Email": False,
            "InMemory": False,
            "IsPledge": False,
            "IsInvoice": False,
            "IsSuccessful": True,
            "IsSupporterLed": False,
            "PayDate": "2024-10-20T19:20:00",
        },
        {
            "EventType": None,  # Invalid EventType
            "EntityID": 5500,
            "TransactionID": 42038,
            "OwnerID": "59EA59FE-BD64-4AB8-A43D-FC000C14BF2C",
            "RecurringPaymentID": -1,
            "MembershipID": -1,
            "GiftFromID": -1,
            "SupporterID": -1,
            "TeamID": -1,
            "PledgeID": -1,
            "StatusID": 1072,
            "StatusDesc": "Posted",
            "Contact": [{}],
            "Attributes": [],
            "Distributions": [],
            "Email": False,
            "InMemory": False,
            "IsPledge": False,
            "IsInvoice": False,
            "IsSuccessful": True,
            "IsSupporterLed": False,
            "PayDate": "2024-10-20T19:20:00",
        },
    ],
)
def test_event_scheme_invalid(invalid_data):
    # region              -----Execution & Assertions-----
    with pytest.raises(ValidationError):
        EventScheme(**invalid_data)
    # endregion

# endregion