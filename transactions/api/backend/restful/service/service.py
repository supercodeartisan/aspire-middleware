# region				-----External Imports-----
import fastapi
from website.settings.third_party.vega import vega_settings
# endregion

# region				-----Internal Imports-----
from .....models import RawVegaWebhook
# endregion

# region			  -----Supporting Variables-----
# endregion


# region			  -----Dependencies-----
async def verify_vega_token(
    x_vega_auth: str = fastapi.Header(...)
) -> None:
    if x_vega_auth != vega_settings.secret_token:
        raise fastapi.HTTPException(
            status_code=400,
            detail="X-Vega-Auth header invalid"
        )


# endregion

# region			  -----Services-----
class VegaWebhookService:
    async def process_webhook(
        self,
        request: fastapi.Request
    ):
        body = await request.json()
        headers = dict(request.headers)
        cookies = dict(request.cookies)

        await RawVegaWebhook.objects.acreate(
            request_body=body,
            headers=headers,
            cookies=cookies
        )
# endregion
