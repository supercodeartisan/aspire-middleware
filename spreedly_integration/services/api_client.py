# region				-----External Imports-----
import requests
# endregion

# region				-----Internal Imports-----
from spreedly_integration.api.backend.restful.schemas.spreedly_transaction_schema import (
    TransactionEnvelope,
    TransactionsResponse
)
# endregion

class SpreedlyAPIClient:
    def __init__(
        self,
        environment_key: str,
        environment_secret: str,

        base_url:str = "https://core.spreedly.com/v1"
    ) -> None:
        self.base_url = base_url

        self.session = requests.Session()
        self.session.auth = (environment_key, environment_secret)

    def get_transaction_details(
        self,
        transaction_token: str
    ) -> TransactionEnvelope:
        response = self.session.get(
            f"{self.base_url}/transactions/{transaction_token}.json"
        )

        response.raise_for_status()

        return TransactionEnvelope(**response.json())
    
    def get_all_transactions_since_token(
        self,
        since_token: str = None,
        state: str = "succeeded",
    ) -> dict:
        query_params = {
            "order": "asc",
            "state": state,
            "count": 100,
        }

        if since_token:
            query_params["since_token"] = since_token

        response = self.session.get(
            f"{self.base_url}/transactions.json",
            params=query_params
        )

        response.raise_for_status()

        return response.json()