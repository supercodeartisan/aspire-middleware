# region				-----External Imports-----
import fastapi
# endregion

# region				-----Internal Imports-----
from ..schemas.spreedly_webhook_transaction_schema import TransactionsResponse
from .....models import RawTransaction
# endregion


# region				-----Webhook Services-----
class WebhookService:
    async def process_webhook(
        self,
        request: fastapi.Request
    ):
        body = await request.json()
        headers = dict(request.headers)
        cookies = dict(request.cookies)

        serialized_transactions = TransactionsResponse.model_validate(body)

        for transaction in serialized_transactions.transactions:
            if transaction.succeeded:
                await RawTransaction.objects.acreate(
                    request_body=transaction.model_dump(),
                    headers=headers,
                    cookies=cookies
                )
# endregion