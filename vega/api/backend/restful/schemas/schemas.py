# region				-----External Imports-----
import pydantic
import typing
from datetime import datetime
# endregion

# region				-----Internal Imports-----
# endregion

# region			  -----Supporting Variables-----
# endregion

class CreateAttribute(pydantic.BaseModel):
    AttributeID: typing.Optional[str] = ""
    AttributeDescription: typing.Optional[str] = ""
    AttributeTypeID: typing.Optional[int] = 0
    AttributeValue: typing.Optional[str] = ""
    IsPaymentAttribute: typing.Optional[str] = ""


class CreateDistributionItem(pydantic.BaseModel):
    _ProductName: typing.Optional[str] = ""
    _ProductSKU: typing.Optional[str] = ""
    DonationDistributionID: typing.Optional[int] = 0
    LogID: typing.Optional[int] = 0
    CategoryID: typing.Optional[int] = 0
    CampaignID: typing.Optional[int] = 0
    AttributeID: typing.Optional[str] = ""
    Amount: typing.Optional[str] = ""
    Quantity: typing.Optional[int] = 0
    TableNo: typing.Optional[int] = 0
    SendByID: typing.Optional[int] = 0
    paytypeid: typing.Optional[str] = ""
    _Ticket_Book: typing.Optional[str] = ""
    _Tickets_Sold: typing.Optional[str] = ""


class CreateDonationSchema(pydantic.BaseModel):
    LogID: typing.Optional[int] = 0
    DonationDate: typing.Optional[str] = ""
    DonationAmount: typing.Optional[float] = 0.0
    FirstName: typing.Optional[str] = ""
    LastName: typing.Optional[str] = ""
    Email: typing.Optional[pydantic.EmailStr] = ""
    Mobile: typing.Optional[str] = ""
    Address1: typing.Optional[str] = ""
    Address2: typing.Optional[str] = ""
    Suburb: typing.Optional[str] = ""
    Region: typing.Optional[str] = ""
    Country: typing.Optional[str] = ""
    PostCode: typing.Optional[str] = ""
    MembCategoryID: typing.Optional[int] = 0
    ReceiptNo: typing.Optional[str] = ""
    Notes: typing.Optional[str] = ""
    isOrg: typing.Optional[int] = 0
    organisationName: typing.Optional[str] = ""
    DonationStatus: typing.Optional[str] = ""
    FrequencyType: typing.Optional[str] = ""
    RecurringPaymentToken: typing.Optional[str] = ""
    NameOnCreditCard: typing.Optional[str] = ""
    MaskedCreditCardNumber: typing.Optional[str] = ""
    CardExpiration: typing.Optional[str] = ""
    PaymentGatewayReference: typing.Optional[str] = ""
    WidgetLicenseID: typing.Optional[int] = 0
    WebReferrer: typing.Optional[str] = ""
    WebTracker: typing.Optional[str] = ""
    Attributes: typing.Optional[typing.List[CreateAttribute]] = []
    Distribution: typing.Optional[typing.List[CreateDistributionItem]] = []
