# region -----External Imports-----
import pytest
from django.conf import settings
from fastapi import status
from website.settings.third_party.vega import vega_settings
import asyncio

# endregion

# region -----Supporting Variables-----
HEADERS = {"X-Vega-Auth": vega_settings.secret_token}
WEBHOOK_URL = "/api/vega/webhook"


# endregion

# region -----Tests-----

@pytest.mark.django_db
async def test_vega_webhook_large_payload(
        async_client,
        mocker,
        events_data,
):
    # region -----Setup-----
    large_events_data = events_data * 1000
    mock_send_task = mocker.patch("website.celery.app.send_task")
    # endregion

    # region -----Execution-----
    response = await async_client.post(
        WEBHOOK_URL,
        headers=HEADERS,
        json=large_events_data,
    )
    # endregion

    # region -----Assertions-----
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "OK"}
    assert mock_send_task.call_count == len(large_events_data)
    # endregion


@pytest.mark.django_db
async def test_vega_webhook_invalid_schema(
        async_client,
        events_data,
):
    # region -----Setup-----
    invalid_events_data = [
        {**event.copy(), "source_data": None} for event in events_data
    ]
    # endregion

    # region -----Execution-----
    response = await async_client.post(
        WEBHOOK_URL,
        headers=HEADERS,
        json=invalid_events_data,
    )
    # endregion

    # region -----Assertions-----
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "OK"}
    # endregion


@pytest.mark.django_db
@pytest.mark.parametrize(
    "headers, "
    "events_data_modifier, "
    "expected_status, "
    "expected_response, "
    "expected_task_calls",
    [
        # region -----Test Cases-----
        (
                {"X-Vega-Auth": vega_settings.secret_token},
                lambda ed: ed,
                status.HTTP_200_OK,
                {"status": "OK"},
                lambda ed: len(ed),
        ),
        (
                {"X-Vega-Auth": "invalid_token"},
                lambda ed: ed,
                status.HTTP_400_BAD_REQUEST,
                {"detail": "X-Vega-Auth header invalid"},
                lambda ed: 0,
        ),
        (
                {},
                lambda ed: ed,
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                {
                    "detail": [
                        {
                            "loc": ["header", "x-vega-auth"],
                            "msg": "Field required",
                            "type": "missing",
                            "input": None,
                        }
                    ]
                },
                lambda ed: 0,
        ),
        (
                {"X-Vega-Auth": vega_settings.secret_token},
                lambda ed: [
                    event.copy() for event in ed if
                    event.update({"TransactionID": None})
                ],
                status.HTTP_200_OK,
                {"status": "OK"},
                lambda ed: len(ed),
        ),
        (
                {"X-Vega-Auth": vega_settings.secret_token},
                lambda ed: [],
                status.HTTP_200_OK,
                {"status": "OK"},
                lambda ed: 0,
        ),
        # endregion
    ],
)
async def test_vega_webhook_various_cases(
        async_client,
        mocker,
        headers,
        events_data_modifier,
        expected_status,
        expected_response,
        expected_task_calls,
        events_data,
):
    # region -----Setup-----
    mock_send_task = mocker.patch("website.celery.app.send_task")
    modified_events_data = events_data_modifier(events_data)
    # endregion

    # region -----Execution-----
    response = await async_client.post(
        WEBHOOK_URL,
        headers=headers,
        json=modified_events_data,
    )
    # endregion

    # region -----Assertions-----
    assert response.status_code == expected_status
    if expected_response is not None:
        assert response.json() == expected_response
    if expected_task_calls is not None:
        assert mock_send_task.call_count == expected_task_calls(
            modified_events_data)
    # endregion

# endregion
