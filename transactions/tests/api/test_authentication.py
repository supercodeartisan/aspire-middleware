# region -----External Imports-----
import pytest
# endregion

# region -----Internal Imports-----
from .fixtures import test_client, events_data

# endregion

# region -----Supporting Variables-----
HEADERS = {"X-Vega-Auth": "default_test_token"}
WEBHOOK_URL = "/api/vega/webhook"


# endregion

# region -----Tests-----
@pytest.mark.django_db
def test_valid_token(
        test_client,
        events_data,
):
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
def test_invalid_token(
        test_client,
        events_data,
):
    # region -----Setup-----
    invalid_headers = {"X-Vega-Auth": "invalid_token"}
    # endregion

    # region -----Execution-----
    response = test_client.post(
        WEBHOOK_URL,
        headers=invalid_headers,
        json=events_data,
    )
    # endregion

    # region -----Assertions-----
    assert response.status_code == 400
    assert response.json() == {"detail": "X-Vega-Auth header invalid"}
    # endregion


@pytest.mark.django_db
def test_missing_token(
        test_client,
        events_data,
):
    # region -----Execution-----
    response = test_client.post(
        WEBHOOK_URL,
        json=events_data,
    )
    # endregion

    # region -----Assertions-----
    assert response.status_code == 422
    assert "detail" in response.json()
    # endregion
# endregion
