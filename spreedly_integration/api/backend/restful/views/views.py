# region				-----External Imports-----
from fastapi_utils.cbv import cbv
import fastapi
# endregion

# region				-----External Imports-----
from ..service import WebhookService

# endregion

# region				-----Supporting Variables-----
router = fastapi.APIRouter(prefix="/spreedly", tags=["Spreedly"])


# endregion

# region				-----Spreedly Webhook View-----
@cbv(router)
class SpreedlyWebhookView:
    def __init__(self):
        self.webhook_service = WebhookService()

    @router.post(
        path="/callback",
        status_code=fastapi.status.HTTP_201_CREATED,
    )
    async def handle_callback(
        self,
        request: fastapi.Request
    ) -> None:
        await self.webhook_service.process_webhook(
            request=request
        )
# endregion
