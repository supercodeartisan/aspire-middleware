# region             -----External Imports-----
import json
import typing
import logging
from alert.models import Alert
from django.db import models as django_models
from campaign import models as campaign_models
from imports.vega.requester.requester import VegaAPIRequester
from spreedly_integration.models import choices as spreedly_choices
from vega.api.backend.restful.schemas import schemas as vega_schemas
# endregion

# region             -----Internal Imports-----
from ...models import Transaction
from ...api.backend.restful import schemas
from ...services.api_client import SpreedlyAPIClient

# endregion

# region             -----Supporting Variables-----
logger = logging.getLogger(__name__)
# endregion

class SpreedlyTransactionService:
    def __init__(
        self,
        raw_transaction_body: dict
    ):
        self.raw_transaction_body = raw_transaction_body

    # region             -----Main Methods-----
    def get_detailed_transaction(
        self,
    ):
        gateway_token = self.raw_transaction_body.get("gateway_token")

        if not gateway_token:
            error_message = (
                f"Gateway token not found in raw transaction body."
            )

            self.create_alert(
                error_message=error_message
            )

            raise ValueError(error_message)

        vega_campaign = (
            campaign_models.Campaign.objects
            .filter(
                spreedly_gateway_tokens__contains=gateway_token
            )
            .first()
        )

        if not vega_campaign:
            error_message = (
                f"Vega campaign with gateway token {self.raw_transaction_body.get('gateway_token')} not found."
            )

            self.create_alert(
                error_message=error_message
            )

            raise ValueError(error_message)

        # If we the Vega campaign has no valid credentials, we log an error and create an alert
        if not self.campaign_has_valid_credentials(vega_campaign):
            error_message = (
                f"Vega campaign with ID {vega_campaign.pk} has invalid or missing credentials."
            )

            self.create_alert(
                error_message=error_message
            )

            raise ValueError(error_message)

        # Once we have validated all the necessary fields, we can proceed
        spreedly_api_client = self.get_spreedly_api_client(vega_campaign)

        return spreedly_api_client.get_transaction_details(
            transaction_token=self.raw_transaction_body.get("token")
        )

    def get_spreedly_api_client(
        self,
        vega_campaign: campaign_models.Campaign
    ) -> SpreedlyAPIClient:
        return SpreedlyAPIClient(
            environment_key=vega_campaign.spreedly_environment_key,
            environment_secret=vega_campaign.spreedly_environment_secret
        )

    def campaign_has_valid_mappings(
        self,
        vega_campaign: campaign_models.Campaign
    ):
        return vega_campaign.spreedly_gateway_tokens

    def campaign_has_valid_credentials(
        self,
        vega_campaign: campaign_models.Campaign
    ):
        return all([
            vega_campaign.api_url,
            vega_campaign.client_id,
            vega_campaign.client_secret,
            vega_campaign.widget_id,
            vega_campaign.category_id,
            vega_campaign.pay_type_id,
            vega_campaign.spreedly_environment_key,
            vega_campaign.spreedly_environment_secret
        ])

    def create_alert(
        self,
        error_message: str,
    ):
        error_message_template = (
            "Error while sending Spreedly transaction with token: {transaction_id} "
            "to Vega: {error_message}"
        )

        alert = Alert(
            details=error_message_template.format(
                transaction_id=self.raw_transaction_body.get("token"),
                error_message=error_message
            )
        )

        alert.save()
    # endregion