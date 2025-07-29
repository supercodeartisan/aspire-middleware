# region -----External Imports-----
import pytest
from unittest.mock import patch
from django.conf import settings
from website.settings.third_party.vega import vega_settings

# endregion

# region -----Supporting Variables-----
HEADERS = {"X-Vega-Auth": vega_settings.secret_token}
WEBHOOK_URL = "/api/vega/webhook"
# endregion

# region -----Tests-----

@pytest.mark.django_db
def test_sql_injection_attempt(
        test_client,
        events_data,
):
    # region -----Setup-----
    events_data[0]["Attributes"][0]["Attribute"] = "'; DROP TABLE users; --"
    # endregion

    # region -----Mocking-----
    with patch('website.celery.app.send_task') as mock_send_task:
        # region -----Execution-----
        response = test_client.post(
            WEBHOOK_URL,
            headers=HEADERS,
            json=events_data,
        )
        # endregion

        # region -----Assertions-----
        assert response.status_code == 200
        assert mock_send_task.called
        # endregion
    # endregion


@pytest.mark.django_db
def test_idempotency(
        test_client,
        events_data,
):
    # region -----Mocking-----
    with patch('website.celery.app.send_task') as mock_send_task:
        # region -----Execution-----
        response1 = test_client.post(
            WEBHOOK_URL,
            headers=HEADERS,
            json=events_data,
        )
        response2 = test_client.post(
            WEBHOOK_URL,
            headers=HEADERS,
            json=events_data,
        )
        # endregion

        # region -----Assertions-----
        assert response1.status_code == 200
        assert response2.status_code == 200
        assert mock_send_task.call_count == 2
        # endregion
    # endregion

# endregion
