# region				-----External Imports-----
import pydantic
import typing
from datetime import datetime
from spreedly_integration.models import Transaction


# endregion

# region				-----Internal Imports-----
# endregion


# region				-----Distribution Schema-----
class DistributionItem(pydantic.BaseModel):
    ProductName: str = pydantic.Field(
        alias="_ProductName",
        default=""
    )

    ProductSKU: str = pydantic.Field(
        alias="_ProductSKU",
        default=""
    )

    DonationDistributionID: int = pydantic.Field(
        alias="DonationDistributionID",
        default=0
    )

    LogID: int = pydantic.Field(
        alias="LogID",
        default=0
    )

    CategoryID: int = pydantic.Field(
        alias="CategoryID",
        default=0
    )

    CampaignID: int = pydantic.Field(
        alias="CampaignID",
        default=0
    )

    AttributeID: str = pydantic.Field(
        alias="AttrubuteID",
        default=""
    )

    Amount: str = pydantic.Field(
        alias="Amount",
        default="0"
    )

    Quantity: int = pydantic.Field(
        alias="Quantity",
        default=1
    )

    TableNo: int = pydantic.Field(
        alias="TableNo",
        default=0
    )

    SendByID: int = pydantic.Field(
        alias="SendByID",
        default=0
    )

    PayTypeID: str = pydantic.Field(
        alias="paytypeid",
        default=""
    )

    TicketBook: str = pydantic.Field(
        alias="_Ticket_Book",
        default=""
    )
    
    TicketsSold: str = pydantic.Field(
        alias="_Tickets_Sold",
        default=""
    )

    class Config:
        populate_by_name = True
        from_attributes = True

        @staticmethod
        def default_serializer(obj):
            if isinstance(
                    obj,
                    datetime
            ):
                return obj.isoformat()
            raise TypeError(
                f"Object of type {type(obj).__name__} is not JSON serializable")
    # endregion


# region				-----Donation Schema-----
class DonationData(pydantic.BaseModel):
    DonationDate: typing.Optional[datetime] = None
    DonationAmount: float = 0.0
    FirstName: str = ""
    LastName: str = ""
    Email: str = ""
    Mobile: str = ""
    Address1: str = ""
    Address2: str = ""
    Suburb: str = ""
    Region: str = ""
    Country: str = ""
    PostCode: str = ""
    Notes: str = ""
    DonationStatus: str = ""
    NameOnCreditCard: str = ""
    MaskedCreditCardNumber: str = ""
    PaymentGatewayReference: str = ""
    Distribution: typing.List[DistributionItem] = []

    @pydantic.field_validator(
        "DonationAmount",
        mode="before"
    )
    @classmethod
    def parse_donation_amount(
        cls,
        value
    ):
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0

    @classmethod
    def from_transaction(
        cls,
        transaction: Transaction
    ) -> "DonationData":
        status = (
            "Approved" if transaction.state == "succeeded"
            else transaction.state or "Failed"
        )
        
        notes = " - ".join(
            filter(None, [
                transaction.message,
                f"Gateway transaction: {transaction.gateway_transaction_id}"
                if transaction.gateway_transaction_id else None
            ])
        )

        return cls(
            DonationDate=transaction.created_at,
            DonationAmount=transaction.amount,
            FirstName=transaction.payment_method_first_name or "",
            LastName=transaction.payment_method_last_name or "",
            Email=transaction.payment_method_email or "",
            Mobile=transaction.shipping_phone_number or "",
            Address1=transaction.shipping_address1 or "",
            Address2=transaction.shipping_address2 or "",
            Suburb=transaction.shipping_city or "",
            Region=transaction.shipping_state or "",
            Country=transaction.shipping_country or "",
            PostCode=transaction.shipping_zip or "",
            Notes=notes,
            DonationStatus=status,
            NameOnCreditCard=transaction.payment_method_full_name or "",
            MaskedCreditCardNumber=transaction.payment_method_number or "",
            PaymentGatewayReference=transaction.gateway_transaction_id or ""
        )
# endregion
