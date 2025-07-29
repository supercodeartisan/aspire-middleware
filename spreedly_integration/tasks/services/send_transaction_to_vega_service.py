# region             -----External Imports-----
import json
import typing
import logging
from alert.models import Alert
from django.db import models as django_models
from campaign import models as campaign_models
from spreedly_integration.models import choices as spreedly_choices
from vega.api.backend.restful.schemas import schemas as vega_schemas
# endregion

# region             -----Internal Imports-----
from ...models import Transaction
from ...api.backend.restful.schemas import DonationData, DistributionItem
from ...api.backend.restful.schemas import spreedly_transaction_schema
from imports.vega.requester.requester import VegaAPIRequester

# endregion

# region             -----Supporting Variables-----
logger = logging.getLogger(__name__)


# endregion

class SpreedlyToVegaTransactionService:
    def __init__(
        self,
        spreedly_transaction_id: int
    ):
        self.spreedly_transaction_metadata_fields = [
            "site_url",
            "site_name",
            "order_type",
            "utm_medium",
            "utm_source",
            "wc_order_id",
            "wc_order_key",
            "customer_email",
            "customer_phone",
            "utm_webtracker",
            "utm_order_origin",
            "customer_last_name",
            "customer_first_name"
        ]

        self.spreedly_transaction_id = spreedly_transaction_id

    # region             -----Main Methods-----
    def send_transaction_to_vega(self):
        spreedly_transaction = (
            Transaction.objects
            .filter(pk=self.spreedly_transaction_id)
            .first()
        )

        serialized_spreedly_transaction = (
            spreedly_transaction_schema.TransactionEnvelope.model_validate(
                spreedly_transaction.detailed_transaction_data
            )
        ).transaction

        # Firstly, we need to validate all the data we can before we are going to send the transaction
        # If we cannot find the transaction, we log an error and create an alert
        if not spreedly_transaction:
            error_message = (
                f"Spreedly transaction with ID {self.spreedly_transaction_id} not found."
            )
            
            self.create_alert(
                error_message=error_message
            )

            raise ValueError(error_message)
        
        vega_campaign = (
            campaign_models.Campaign.objects
            .filter(
                spreedly_gateway_tokens__contains=serialized_spreedly_transaction.gateway_token
            )
            .prefetch_related("spreedly_to_vega_mappings")
            .first()
        )

        # If we cannot find the Vega campaign, we log an error and create an alert
        if not vega_campaign:
            error_message = (
                f"Vega campaign for Spreedly transaction with ID {self.spreedly_transaction_id} not found."
            )

            self.create_alert(
                error_message=error_message
            )

            raise ValueError(error_message)

        # If we the Vega campaign has no valid credentials, we log an error and create an alert
        if not self.campaign_has_valid_credentials(vega_campaign):
            error_message = (
                f"Vega campaign with ID {vega_campaign.pk} has invalid credentials."
            )

            self.create_alert(
                error_message=error_message
            )

            raise ValueError(error_message)
        
        # If the Vega campaign doesn't have valid mappings, we log an error and create an alert
        if not self.campaign_has_valid_mappings(vega_campaign):
            error_message = (
                f"Vega campaign with ID {vega_campaign.pk} has no valid Spreedly to Vega mappings."
            )

            self.create_alert(
                error_message=error_message
            )

            raise ValueError(error_message)
        
        # After we have validated that we have all the necessary data we need we can move forward
        vega_api_client = self.get_vega_api_client(vega_campaign)

        try:
            vega_transaction = self.get_spreedly_to_vega_transaction_data(
                spreedly_to_vega_mappings=vega_campaign.spreedly_to_vega_mappings.all(),
                spreedly_transaction=serialized_spreedly_transaction,
                vega_campaign=vega_campaign
            )

            print(f"{vega_transaction.model_dump()=}")

            vega_transaction_response = vega_api_client.send_transaction(
                transaction_data=vega_transaction.model_dump()
            )

            # In this case it means, that transaction can not be created
            if not "LogID" in vega_transaction_response:
                error_message = (
                    f"Couldn't send the Spreedly transaction with ID {self.spreedly_transaction_id} to VEGA."
                )

                self.create_alert(
                    error_message=error_message
                )

                raise ValueError(error_message)

            return vega_transaction_response
        except Exception as error:
            self.create_alert(
                error_message=str(error)
            )

            raise error
    
    def update_transaction_with_vega_response(
        self,
        vega_response: typing.Dict
    ):
        spreedly_transaction = (
            Transaction.objects
            .filter(pk=self.spreedly_transaction_id)
            .first()
        )

        if not spreedly_transaction:
            error_message = (
                f"Spreedly transaction with ID {self.spreedly_transaction_id} not found. On updating with Vega response."
            )
            
            self.create_alert(
                error_message=error_message
            )

            raise ValueError(error_message)

        spreedly_transaction.vega_raw_transaction = vega_response
        spreedly_transaction.save()

    def get_spreedly_to_vega_transaction_data(
        self,
        spreedly_to_vega_mappings: typing.List[django_models.Model],
        vega_campaign: campaign_models.Campaign,
        spreedly_transaction: spreedly_transaction_schema.TransactionReponse
    ) -> vega_schemas.CreateDonationSchema:
        vega_attributes = self.get_spreedly_to_vega_attributes(
            spreedly_to_vega_mappings=spreedly_to_vega_mappings,
            spreedly_transaction=spreedly_transaction
        )

        spreedly_frequency_type = (
            spreedly_transaction.transaction_metadata.get("order_type")
        )

        vega_transaction_type = (
            "Monthly" if spreedly_frequency_type in ["subscription", "renewal"] else "OneOff"
        )

        print(spreedly_transaction)

        vega_transaction = vega_schemas.CreateDonationSchema(
            LogID=0,
            DonationDate=str(spreedly_transaction.created_at),
            DonationAmount=str(round(spreedly_transaction.amount / 100, 2)),
            DonationCurrency=spreedly_transaction.currency_code,
            DonationType=spreedly_transaction.transaction_type,
            FirstName=spreedly_transaction.transaction_metadata.get("customer_first_name", ""),
            LastName=spreedly_transaction.transaction_metadata.get("customer_last_name", ""),
            Email=self.get_spreedly_custom_field_value(
                spreedly_transaction=spreedly_transaction,
                vega_field_name=spreedly_choices.SpreedlyFieldsEnum.CUSTOMER_EMAIL.value
            ),
            DonationStatus="Approved",
            FrequencyType=vega_transaction_type,
            Mobile=spreedly_transaction.transaction_metadata.get("customer_phone", ""), # We can get it from Spreedly
            Address1=(
                spreedly_transaction.billing_address.address1 
                if spreedly_transaction.billing_address else ""
            ),
            Address2=(
                spreedly_transaction.billing_address.address2 
                if spreedly_transaction.billing_address else ""
            ),
            Suburb=(
                spreedly_transaction.billing_address.city 
                if spreedly_transaction.billing_address else ""
            ),
            Region=(
                spreedly_transaction.billing_address.state 
                if spreedly_transaction.billing_address else ""
            ),
            Country=(
                spreedly_transaction.billing_address.country 
                if spreedly_transaction.billing_address else ""
            ),
            PostCode=(
                spreedly_transaction.billing_address.zip 
                if spreedly_transaction.billing_address else ""
            ),
            Notes=self.get_vega_notes(
                spreedly_to_vega_mappings=spreedly_to_vega_mappings,
                spreedly_transaction=spreedly_transaction
            ),
            RecurringPaymentToken="",
            NameOnCreditCard=(
                spreedly_transaction.billing_address.name
                if spreedly_transaction.billing_address else ""
            ),
            MaskedCreditCardNumber="", # We can get it from Spreedly
            PaymentGatewayReference=spreedly_transaction.gateway_transaction_id,
            WidgetLicenseID=vega_campaign.widget_id,
            WebReferrer=self.get_vega_attribute_id(
                spreedly_to_vega_mappings,
                spreedly_choices.SpreedlyFieldsEnum.HTTP_REFERER.value
            ),
            isOrg=0,
            WebTracker=self.get_vega_attribute_id(
                spreedly_to_vega_mappings,
                spreedly_choices.SpreedlyFieldsEnum.HTTP_REFERER.value
            ),
            Attributes=vega_attributes,
            Distribution=self.get_spreedly_to_vega_distribution_data(
                vega_campaign=vega_campaign,
                spreedly_transaction=spreedly_transaction
            )
        )

        return vega_transaction
    
    def get_spreedly_to_vega_distribution_data(
        self,
        vega_campaign: campaign_models.Campaign,
        spreedly_transaction: spreedly_transaction_schema.Transaction
    ) -> vega_schemas.CreateDistributionItem:
        string_items = self.get_spreedly_custom_field_value(
            spreedly_transaction=spreedly_transaction,
            vega_field_name="wc_product_id"
        )

        splitted_items = string_items.split(",")

        distribution_data = []

        for item in splitted_items:
            distribution = vega_schemas.CreateDistributionItem(
                _ProductName="",
                _ProductSKU="",
                DonationDistributionID=0,
                LogID=0,
                CategoryID=vega_campaign.category_id,
                CampaignID=vega_campaign.vega_id,
                AttributeID=item,
                Amount=str(round(spreedly_transaction.amount / 100, 2)),
                Quantity=1,
                TableNo=0,
                SendByID=0,  # This should be set based on the campaign
                paytypeid=vega_campaign.pay_type_id,
                _Ticket_Book="",
                _Tickets_Sold=""
            )

            distribution_data.append(distribution)

        return distribution_data
    
    def get_vega_notes(
        self,
        spreedly_to_vega_mappings: typing.List[django_models.Model],
        spreedly_transaction: Transaction
    ) -> str:
        notes = []

        for vega_attribute in spreedly_to_vega_mappings:
            spreedly_value = self.get_spreedly_custom_field_value(
                spreedly_transaction=spreedly_transaction,
                vega_field_name=vega_attribute.spreedly_transaction_attribute
            )

            if spreedly_value:
                notes.append(
                    f"{vega_attribute.attribute_description}: {spreedly_value}"
                )

        return "\n".join(notes) if notes else ""

    def get_vega_attribute_id(
        self,
        vega_attributes: typing.List[django_models.Model],
        attribute_name: str
    ) -> str:
        for attribute in vega_attributes:
            if attribute.spreedly_transaction_attribute == attribute_name:
                return attribute.attribute_id

        return ""

    def get_spreedly_to_vega_attributes(
        self,
        spreedly_to_vega_mappings: typing.List[django_models.Model],
        spreedly_transaction: Transaction
    ) -> typing.Dict:
        vega_attributes = []

        for vega_attribute in spreedly_to_vega_mappings:
            spreedly_value = self.get_spreedly_custom_field_value(
                vega_field_name=vega_attribute.spreedly_transaction_attribute,
                spreedly_transaction=spreedly_transaction,
            )

            vega_attributes.append(
                vega_schemas.CreateAttribute(
                    AttributeDescription=(
                        vega_attribute.attribute_description + spreedly_value
                    ),
                    IsPaymentAttribute="True" if vega_attribute.is_payment_attribute else "False",
                    AttributeTypeID=vega_attribute.attribute_type_id,
                    AttributeID=vega_attribute.attribute_id,
                    AttributeValue=spreedly_value
                )
            )

        return vega_attributes
    # endregion

    # region             -----Helping Methods-----
    def get_spreedly_custom_field_value(
        self,
        spreedly_transaction: Transaction,
        vega_field_name: str
    ) -> str:
        if not (
            vega_field_name in 
            self.spreedly_transaction_metadata_fields
        ):
            spreedly_value = str(
                getattr(
                    spreedly_transaction,
                    vega_field_name,
                    ""
                )
            )
        else:
            transaction_metadata = spreedly_transaction.transaction_metadata or {}

            spreedly_value = str(
                transaction_metadata.get(vega_field_name, "")
            )

        return spreedly_value

    def get_vega_api_client(
        self,
        vega_campaign: campaign_models.Campaign
    ) -> VegaAPIRequester:
        return VegaAPIRequester(
            client_password=vega_campaign.client_secret,
            client_id=vega_campaign.client_id,
            base_url=vega_campaign.api_url,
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
            vega_campaign.category_id
        ])

    def create_alert(
        self,
        error_message: str,
    ):
        error_message_template = (
            "Error while sending Spreedly transaction with ID: {transaction_id} "
            "to Vega: {error_message}"
        )

        alert = Alert(
            details=error_message_template.format(
                transaction_id=self.spreedly_transaction_id,
                error_message=error_message
            )
        )

        alert.save()
    # endregion