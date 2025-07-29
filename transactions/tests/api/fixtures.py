# region -----External Imports-----
import pytest
import pytest_asyncio
from httpx import AsyncClient
from asgi_lifespan import LifespanManager
from fastapi.testclient import TestClient
# endregion

# region				-----Internal Imports-----
from website.asgi import app
# endregion

# region -----Session Fixtures-----
@pytest.fixture(scope="session")
def test_client():
    return TestClient(app)
# endregion

# region -----Async Fixtures-----
@pytest_asyncio.fixture
async def async_client():
    async with LifespanManager(app):
        async with AsyncClient(app=app, base_url="http://testserver") as client:
            yield client
# endregion

# region -----Test Data Fixtures-----
@pytest.fixture
def events_data():
    return [
        {
            "Attributes": [
                {
                    "ActiveFlag": True,
                    "Attribute": "Test Branch 1",
                    "AttributeID": 258313,
                    "PaymentAttributeID": 3043593,
                    "TransactionID": 42038
                }
            ],
            "CCToken": -1,
            "ClientName": "Taras Org",
            "Contact": [
                {
                    "Email": "coyle.tara@gmail.com",
                    "EntityID": 5500,
                    "EntityName": "Tara Coyle ++",
                    "FirstName": "Tara",
                    "LastName": "Coyle ++"
                }
            ],
            "CreatedDate": "2024-10-21T08:20:29.857",
            "Distributions": [
                {
                    "Campaign": "RSVP-4",
                    "CampaignID": 3139,
                    "CreatedDate": "2024-10-21T08:20:29.903",
                    "DistributionID": 41539,
                    "GlCode": "Web Event",
                    "GlCodeID": 2052,
                    "OwnerID": "59EA59FE-BD64-4AB8-A43D-FC000C14BF2C",
                    "PayAmount": 10,
                    "PayType": "Cash",
                    "PayTypeID": 181624,
                    "Product": "RSVP",
                    "ProductID": 1969,
                    "TransactionID": 42038
                },
                {
                    "Campaign": "RSVP-4",
                    "CampaignID": 3139,
                    "CreatedDate": "2024-10-21T08:20:29.953",
                    "DistributionID": 41540,
                    "GlCode": "Web Event",
                    "GlCodeID": 2052,
                    "OwnerID": "59EA59FE-BD64-4AB8-A43D-FC000C14BF2C",
                    "PayAmount": 990,
                    "PayType": "Cash",
                    "PayTypeID": 181624,
                    "ProductID": -1,
                    "TransactionID": 42038
                }
            ],
            "Email": False,
            "EntityID": 5500,
            "EventType": "Insert",
            "GiftFromID": -1,
            "InMemory": False,
            "IsInvoice": False,
            "IsPledge": False,
            "IsSuccessful": True,
            "IsSupporterLed": False,
            "MembershipID": -1,
            "OwnerID": "59EA59FE-BD64-4AB8-A43D-FC000C14BF2C",
            "PayAmount": 1000,
            "PayDate": "2024-10-20T19:20:00",
            "PledgeID": -1,
            "RecurringPaymentID": -1,
            "StatusDesc": "Posted",
            "StatusID": 1072,
            "SupporterID": -1,
            "TeamID": -1,
            "TransactionID": 42038
        }
    ]
# endregion