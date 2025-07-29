# region -----External Imports-----
import pytest
from django.conf import settings
from unittest.mock import ANY
from website.settings.third_party.vega import vega_settings

# endregion

# region -----Supporting Variables-----
HEADERS = {"X-Vega-Auth": vega_settings.secret_token}
WEBHOOK_URL = "/api/vega/webhook"


# endregion

# region -----Tests-----

@pytest.mark.django_db
def test_celery_task_called(
        test_client,
        events_data,
        mocker,
):
    # region -----Setup-----
    mock_send_task = mocker.patch("website.celery.app.send_task")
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
    assert mock_send_task.called
    mock_send_task.assert_called_with(
        name="save_vega_event_to_database",
        kwargs={"event_data": ANY},
    )
    # endregion


@pytest.mark.django_db
def test_celery_exception_handling(
        test_client,
        events_data,
        mocker,
):
    # region -----Setup-----
    mock_send_task = mocker.patch(
        "website.celery.app.send_task",
        side_effect=Exception("Celery error"),
    )
    # endregion

    # region -----Execution-----
    try:
        response = test_client.post(
            WEBHOOK_URL,
            headers=HEADERS,
            json=events_data,
        )
    except Exception as e:
        # region -----Assertions (Exception Case)-----
        assert str(e) == "Celery error"
        # endregion
    else:
        # region -----Assertions (No Exception Case)-----
        assert response.status_code == 200
        assert response.json() == {"status": "OK"}
        assert mock_send_task.called
        # endregion
    # endregion

# endregion
