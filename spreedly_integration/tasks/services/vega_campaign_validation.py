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

class VegaCampaignValidationService:
    def __init__(
        self,
        vega_campaign: campaign_models.Campaign
    ):
        self.vega_campaign = vega_campaign

    # region             -----Main Methods-----
    def validate_vega_campaign(
        self,
    ):
        return self.campaign_has_valid_credentials()

    def campaign_has_valid_credentials(
        self,
    ):
        return all([
            self.vega_campaign.api_url,
            self.vega_campaign.client_id,
            self.vega_campaign.client_secret,
            self.vega_campaign.widget_id,
            self.vega_campaign.category_id,
            self.vega_campaign.pay_type_id,
            self.vega_campaign.spreedly_environment_key,
            self.vega_campaign.spreedly_environment_secret
        ])

    def create_alert(
        self,
        error_message: str,
    ):
        error_message_template = (
            "Error while validation of VEGA Campaign with ID {campaign_id}: {error_message}"
        )

        alert = Alert(
            details=error_message_template.format(
                compaign_id=self.vega_campaign.pk,
                error_message=error_message
            )
        )

        alert.save()
    # endregion