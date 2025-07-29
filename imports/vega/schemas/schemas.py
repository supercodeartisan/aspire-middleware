# region                -----External Imports-----
from pydantic import (
    BaseModel, 
    Field, 
    AliasChoices, 
    EmailStr, 
    model_validator, 
    field_validator
)
from typing import Optional
import datetime
# endregion

# region                -----ContactScheme-----
class ContactScheme(BaseModel):
    entity_id: Optional[int] = Field(
        default=None,
        validation_alias="EntityID"
    )

    first_name: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "FirstName", "firstname"
        )
    )

    last_name: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "LastName", "lastname"
        )
    )

    mobile: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "Mobile", "MobilePhone"
        )
    )

    email: Optional[EmailStr] = Field(
        default=None,
        validation_alias=AliasChoices(
            "EmailAddress", "Email"
        )
    )

    class Config:
        from_attributes = True
# endregion

# region                -----PaymentRecord Model-----
class PaymentRecord(BaseModel):
    org_id: Optional[str] = Field(
        default=None,
        validation_alias="OrgID"
    )

    contact: ContactScheme

    pay_date: Optional[datetime.date] = Field(
        default=None,
        validation_alias=AliasChoices(
            "PayDate", "paydate"
        )
    )

    pay_type: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "PayType", "Paytype"
        )
    )

    pay_amount: Optional[float] = Field(
        default=None,
        validation_alias=AliasChoices(
            "PayAmount", "payamount"
        )
    )

    receipt_no: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "ReceiptNo", "AnnualReceiptNo"
        )
    )

    campaign_header: Optional[str] = Field(
        default=None,
        validation_alias="CampaignHeader"
    )

    campaign: Optional[str] = Field(
        default=None,
        validation_alias="Campaign"
    )

    category: Optional[str] = Field(
        default=None,
        validation_alias="Category"
    )

    payment_branch: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "Payment_Branch", "Payment Branch"
        )
    )

    transaction_id: Optional[int] = Field(
        default=None,
        gt=0,
        validation_alias=AliasChoices(
            "TxnID", "TransactionID"
        )
    )

    pg_reference: Optional[str] = Field(
        default=None,
        validation_alias="PgReference"
    )

    cc_token: Optional[str] = Field(
        default=None,
        validation_alias="CCToken"
    )

    distribution_id: Optional[int] = Field(
        default=None,
        gt=0,
        validation_alias="DistributionID"
    )

    class Config:
        from_attributes = True

    @model_validator(mode="before")
    @classmethod
    def create_sub_models(cls, values: dict) -> dict:
        contact_data = {
            'EntityID': values.get('EntityID'),
            'FirstName': values.get('FirstName') or values.get('firstname'),
            'LastName': values.get('LastName') or values.get('lastname'),
            'Mobile': values.get('Mobile') or values.get('MobilePhone'),
            'EmailAddress': values.get('EmailAddress') or values.get('Email'),
        }

        values['contact'] = contact_data

        return values
# endregion

# region                -----VIP Monthly Sales Query Counts Model-----
class VIPMonthlySalesScheme(BaseModel):
    in_organization: str = Field(
        ...,
        validation_alias="In Organisation"
    )

    entity_id: int = Field(
        ...,
        validation_alias="EntityID"
    )

    guid: str = Field(
        ...,
        validation_alias="GUID"
    )

    entity_name: str = Field(
        ...,
        validation_alias="EntityName"
    )
    
    vega_id: int = Field(
        ...,
        validation_alias="Vega ID"
    )

    address1: Optional[str] = Field(
        default=None,
        validation_alias="Address1"
    )

    address2: Optional[str] = Field(
        default=None,
        validation_alias="Address2"
    )

    suburb: Optional[str] = Field(
        default=None,
        validation_alias="Suburb"
    )

    city: Optional[str] = Field(
        default=None,
        validation_alias="Suburb"
    )

    post_code: Optional[str] = Field(
        default=None,
        validation_alias="PostCode"
    )

    country: Optional[str] = Field(
        default=None,
        validation_alias="Country"
    )

    salutation: Optional[str] = Field(
        default=None,
        validation_alias="Salutation"
    )

    mobile: Optional[str] = Field(
        default=None,
        validation_alias="Mobile"
    )

    region: Optional[str] = Field(
        default=None,
        validation_alias="Region"
    )

    start_date: Optional[datetime.date] = Field(
        default=None,
        validation_alias="Start Date"
    )

    active_flag: Optional[bool] = Field(
        default=None,
        validation_alias="Active Flag"
    )

    supp_id: Optional[int] = Field(
        ...,
        validation_alias="SuppID"
    )

    entity_guid: Optional[str] = Field(
        ...,
        validation_alias="EntityGuid"
    )

    transaction_id_any: Optional[int] = Field(
        ...,
        validation_alias="TransactionIDAny1"
    )

    pay_amount_any: Optional[float] = Field(
        ...,
        validation_alias="PayAmountAny1"
    )

    attribute_1: Optional[str] = Field(
        ...,
        validation_alias="Attribute1"
    )

    owner_id: Optional[str] = Field(
        ...,
        validation_alias="OwnerID"
    )

    user_guid: Optional[str] = Field(
        default=None,
        validation_alias="UserGUID"
    )

    class Config:
        from_attributes = True

    @field_validator("start_date", mode="before")
    @classmethod
    def parse_start_date(cls, value: str) -> datetime.date:
        if isinstance(value, str):
            try:
                date_obj = datetime.datetime.strptime(value, "%d/%m/%Y")
                
                return date_obj.date()
            except ValueError as e:
                raise ValueError(f"Invalid date format for {value}. Expected DD/MM/YYYY.") from e
        
        return value
# endregion