# region				-----External Imports-----
import pytest
import asyncio
from django.conf import settings
from website.settings.third_party.vega import vega_settings



# endregion

# region -----Tests-----

@pytest.mark.asyncio
@pytest.mark.django_db
async def test_concurrent_requests(
        async_client,
        events_data
):
    # region -----Setup-----
    headers = {"X-Vega-Auth": vega_settings.secret_token}

    async def send_request():
        # region -----Execution-----
        response = await async_client.post(
            "/api/vega/webhook",
            headers=headers,
            json=events_data
        )
        # endregion

        # region -----Assertions-----
        assert response.status_code == 200
        assert response.json() == {"status": "OK"}
        # endregion

    # endregion

    # region -----Concurrent Execution-----
    tasks = [send_request() for _ in range(10)]
    await asyncio.gather(*tasks)
    # endregion

# endregion
