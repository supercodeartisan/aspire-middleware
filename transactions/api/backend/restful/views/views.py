# region				-----External Imports-----
import fastapi
from fastapi_utils.cbv import cbv
# endregion

# region				-----Internal Imports-----
from .. import service
# endregion

# region			  -----Supporting Variables-----
# endregion

router = fastapi.APIRouter(
    prefix="/vega",
    tags=["vega"],
    dependencies=[fastapi.Depends(service.verify_vega_token)]
)

@cbv(router)
class VegaWebhookView:
    def __init__(self):
        self.webhook_service = service.VegaWebhookService()

    @router.post(
        path="/webhook",
        status_code=fastapi.status.HTTP_204_NO_CONTENT,
    )
    async def vega_webhook(
        self,
        request: fastapi.Request
    ) -> None:
        await self.webhook_service.process_webhook(
            request=request
        )
