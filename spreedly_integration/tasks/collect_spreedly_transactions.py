# region				-----External Imports-----
import logging
from celery import shared_task

from campaign import models as campaign_models
from spreedly_integration.services.api_client import SpreedlyAPIClient
from spreedly_integration.models import RawTransaction
from .services.vega_campaign_validation import VegaCampaignValidationService
# endregion

# region				-----Supporting Variables-----
logger = logging.getLogger(__name__)
# endregion


@shared_task(name="collect_spreedly_transactions")
def collect_spreedly_transactions():
    logger.info("Collecting Spreedly transactions...")

    available_vega_campaigns = campaign_models.Campaign.objects.all()

    for available_vega_campaign in available_vega_campaigns:
        validation_service = VegaCampaignValidationService(available_vega_campaign)

        if not validation_service.validate_vega_campaign():

            validation_service.create_alert("Invalid VEGA campaign credentials.")
            continue

        # If the VEGA campaign is valid, we can proceed with collecting Spreedly transactions
        spreedly_client = SpreedlyAPIClient(
            environment_key=available_vega_campaign.spreedly_environment_key,
            environment_secret=available_vega_campaign.spreedly_environment_secret
        )

        latest_campaign_transaction = RawTransaction.objects.filter(
            campaign=available_vega_campaign
        ).order_by("-created_at").first()
        
        last_spreedly_transaction_token = None

        if latest_campaign_transaction:
            last_spreedly_transaction_token = (
                latest_campaign_transaction.request_body.get("token")
            )

        spreedly_transactions = spreedly_client.get_all_transactions_since_token(
            since_token=last_spreedly_transaction_token
        )

        logger.info(f"Fetched {len(spreedly_transactions.get('transactions', []))} transactions for campaign {available_vega_campaign.name}.")

        for spreedly_transaction in spreedly_transactions.get("transactions", []):
            if spreedly_transaction.get("payment_method", {}):
                RawTransaction.objects.create(
                    request_body=spreedly_transaction,
                    campaign=available_vega_campaign
                )

    logger.info("Finished collecting Spreedly transactions.")