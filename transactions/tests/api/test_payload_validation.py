# region -----External Imports-----
import pytest
from django.conf import settings
from website.settings.third_party.vega import vega_settings

# endregion

# region -----Supporting Variables-----
HEADERS = {"X-Vega-Auth": vega_settings.secret_token}
WEBHOOK_URL = "/api/vega/webhook"
# endregion

# region -----Tests-----
@pytest.mark.django_db
def test_invalid_payload(
        test_client,
):
    # region -----Setup-----
    events_data = {"invalid": "data"}
    # endregion

    # region -----Execution-----
    response = test_client.post(
        WEBHOOK_URL,
        headers=HEADERS,
        json=events_data,
    )
    # endregion

    # region -----Assertions-----
    assert response.status_code == 422
    assert "detail" in response.json()
    # endregion


@pytest.mark.django_db
def test_missing_source_data(
        test_client,
        events_data,
):
    # region -----Setup-----
    for event in events_data:
        event["RecurringPaymentID"] = -1
    # endregion

    # region -----Execution-----
    response = test_client.post(
        WEBHOOK_URL,
        headers=HEADERS,
        json=events_data,
    )
    # endregion

    # region -----Assertions-----
    assert response.status_code == 200
    assert response.json() == {"status": "OK"}
    # endregion


@pytest.mark.django_db
def test_empty_events(
        test_client,
):
    # region -----Setup-----
    events_data = []
    # endregion

    # region -----Execution-----
    response = test_client.post(
        WEBHOOK_URL,
        headers=HEADERS,
        json=events_data,
    )
    # endregion

    # region -----Assertions-----
    assert response.status_code == 200
    assert response.json() == {"status": "OK"}
    # endregion

# endregion
