# region				-----External Imports-----
import uuid
import pydantic
import typing
import datetime
# endregion

# region				-----Internal Imports-----
from ..... import choices
# endregion

# region			  -----Supporting Variables-----
# endregion


def get_scheme_values_from_dict(scheme: pydantic.BaseModel, values: typing.Dict) -> typing.Dict:
    return {
        v.validation_alias: values.get(v.validation_alias)
        for k, v in scheme.model_fields.items()
    }


class OwnerScheme(pydantic.BaseModel):
    vega_id: pydantic.UUID4 = pydantic.Field(..., validation_alias="OwnerID")


class RecurringPaymentScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="RecurringPaymentID")


class MembershipScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="MembershipID")


class GifterScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="GiftFromID")


class SupporterScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="SupporterID")


class TeamScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="TeamID")


class PledgeScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="PledgeID")
    reference: str = pydantic.Field(..., validation_alias="PgReference")


class CampaignScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="CampaignID")
    name: str = pydantic.Field(..., validation_alias="Campaign")


class ProductScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="ProductID")
    name: str = pydantic.Field(..., validation_alias="Product")


class GeneralLedgerScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="GlCodeID")
    code: str = pydantic.Field(..., validation_alias="GlCode")


class PaymentTypeScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="PayTypeID")
    name: str = pydantic.Field(..., validation_alias="PayType")


class ContactScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="EntityID")
    full_name: str = pydantic.Field(..., validation_alias="EntityName")
    first_name: str = pydantic.Field(..., validation_alias="FirstName")
    last_name: str = pydantic.Field(..., validation_alias="LastName")
    email: typing.Optional[pydantic.EmailStr] = pydantic.Field(
        default=None, 
        validation_alias="Email"
    )
    phone: typing.Optional[str] = pydantic.Field(
        default=None,
        validation_alias="MobilePhone"
    )


class TransactionStatusScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="StatusID")
    name: str = pydantic.Field(..., validation_alias="StatusDesc")


class TransactionAttributeScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="PaymentAttributeID")
    attribute_id: int = pydantic.Field(..., validation_alias="AttributeID")
    active_flag: bool = pydantic.Field(..., validation_alias="ActiveFlag")
    value: typing.Optional[str] = pydantic.Field(
        default=None,
        validation_alias="Attribute"
    )


class DistributionScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="DistributionID")
    amount: float = pydantic.Field(..., validation_alias="PayAmount")
    created_at: datetime.datetime = pydantic.Field(..., validation_alias="CreatedDate")

    owner: OwnerScheme
    payment_type: PaymentTypeScheme
    general_ledger: GeneralLedgerScheme
    campaign: CampaignScheme
    product: typing.Optional[ProductScheme] = None

    @property
    def relations(self) -> typing.List[str]:
        return (
            "owner",
            "payment_type",
            "general_ledger",
            "campaign",
            "product"
        )

    @pydantic.model_validator(mode="before")
    @classmethod
    def create_sub_models(cls, values: typing.Any) -> typing.Any: 
        values["owner"] = get_scheme_values_from_dict(OwnerScheme, values)
        values["payment_type"] = get_scheme_values_from_dict(PaymentTypeScheme, values)
        values["general_ledger"] = get_scheme_values_from_dict(GeneralLedgerScheme, values)
        values["campaign"] = get_scheme_values_from_dict(CampaignScheme, values)
        values["product"] = None if values["ProductID"] == -1 else \
            get_scheme_values_from_dict(ProductScheme, values)

        return values


class TransactionScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="TransactionID")
    client_name: str = pydantic.Field(..., validation_alias="ClientName")
    amount: float = pydantic.Field(..., validation_alias="PayAmount")
    email: bool = pydantic.Field(..., validation_alias="Email")
    in_memory: bool = pydantic.Field(..., validation_alias="InMemory")
    in_pledge: bool = pydantic.Field(..., validation_alias="IsPledge")
    is_invoice: bool = pydantic.Field(..., validation_alias="IsInvoice")
    is_successful: bool = pydantic.Field(..., validation_alias="IsSuccessful")
    is_supported_led: bool = pydantic.Field(..., validation_alias="IsSupporterLed")
    payment_date: datetime.datetime = pydantic.Field(..., validation_alias="PayDate")
    annual_receipt_no: typing.Optional[str] = pydantic.Field(
        default=None,
        validation_alias="AnnualReceiptNo"
    )
    annual_receipt_date: typing.Optional[datetime.datetime] = pydantic.Field(
        default=None,
        validation_alias="AnnualReceiptDate"
    )
    owner: OwnerScheme
    status: TransactionStatusScheme
    recurring_payment: typing.Optional[RecurringPaymentScheme] = None
    membership: typing.Optional[MembershipScheme] = None
    gifter: typing.Optional[GifterScheme] = None
    supporter: typing.Optional[SupporterScheme] = None
    team: typing.Optional[TeamScheme] = None
    pledge: typing.Optional[PledgeScheme] = None
    contact: ContactScheme
    distributions: typing.List[DistributionScheme] = pydantic.Field(
        ..., 
        validation_alias="Distributions"
    )
    attributes: typing.List[TransactionAttributeScheme] = pydantic.Field(
        ..., 
        validation_alias="Attributes"
    )

    @property
    def relations(self) -> typing.List[str]:
        return (
            "owner",
            "status",
            "recurring_payment",
            "membership",
            "gifter",
            "supporter",
            "team",
            "pledge",
            "contact",
            "distributions",
            "attributes"
        )

    @classmethod
    def check_relation_on_empty_value(
        cls, scheme: pydantic.BaseModel, values: typing.Dict, pk: str
    ) -> typing.Dict | None:
        return None if values[pk] == -1 \
            else get_scheme_values_from_dict(scheme, values)

    @pydantic.model_validator(mode="before")
    @classmethod
    def create_sub_models(cls, values: typing.Any) -> typing.Any:     
        values["owner"] = get_scheme_values_from_dict(OwnerScheme, values)
        values["status"] = get_scheme_values_from_dict(TransactionStatusScheme, values)
        values["recurring_payment"] = cls.check_relation_on_empty_value(
            RecurringPaymentScheme, values, "RecurringPaymentID"
        )
        values["membership"] = cls.check_relation_on_empty_value(
            MembershipScheme, values, "MembershipID"
        )
        values["gifter"] = cls.check_relation_on_empty_value(
            GifterScheme, values, "GiftFromID"
        )
        values["supporter"] = cls.check_relation_on_empty_value(
            SupporterScheme, values, "SupporterID"
        )
        values["team"] = cls.check_relation_on_empty_value(
            TeamScheme, values, "TeamID"
        )
        values["pledge"] = cls.check_relation_on_empty_value(
            PledgeScheme, values, "PledgeID"
        )

        values["contact"] = values["Contact"][0]

        return values


class EventScheme(pydantic.BaseModel):
    vega_id: int = pydantic.Field(..., validation_alias="EntityID")
    event_type: typing.Optional[choices.EventType] = pydantic.Field(
        ..., validation_alias="EventType"
    )
    status: str = choices.EventStatus.CREATED
    source_data: typing.Dict = None

    transaction: TransactionScheme

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                        "EventType": "Insert",
                        "TransactionID": 42038,
                        "OwnerID": "59EA59FE-BD64-4AB8-A43D-FC000C14BF2C",
                        "ClientName": "Taras Org",
                        "EntityID": 5500,
                        "PayDate": "2024-10-20T19:20:00",
                        "PayAmount": 1000.0000,
                        "StatusID": 1072,
                        "StatusDesc": "Posted",
                        "RecurringPaymentID": -1,
                        "MembershipID": -1,
                        "GiftFromID": -1,
                        "Email": False,
                        "InMemory": False,
                        "IsPledge": False,
                        "IsInvoice": False,
                        "CreatedDate": "2024-10-21T08:20:29.857",
                        "IsSuccessful": True,
                        "IsSupporterLed": False,
                        "SupporterID": -1,
                        "TeamID": -1,
                        "AnnualReceiptNo": None,
                        "AnnualReceiptDate": None,
                        "PledgeID": -1,
                        "PgReference": None,
                        "CCToken": -1,
                        "Contact": [
                            {
                                "EntityID": 5500,
                                "EntityName": "Tara Coyle ++",
                                "FirstName": "Tara",
                                "LastName": "Coyle ++",
                                "Email": "coyle.tara@gmail.com",
                                "MobilePhone": None
                            }
                        ],
                        "Distributions": [
                            {
                                "DistributionID": 41539,
                                "TransactionID": 42038,
                                "OwnerID": "59EA59FE-BD64-4AB8-A43D-FC000C14BF2C",
                                "GlCodeID": 2052,
                                "GlCode": "Web Event",
                                "CampaignID": 3139,
                                "Campaign": "RSVP-4",
                                "PayAmount": 10.0000,
                                "CreatedDate": "2024-10-21T08:20:29.903",
                                "ProductID": 1969,
                                "Product": "RSVP",
                                "PayTypeID": 181624,
                                "PayType": "Cash"
                            },
                            {
                                "DistributionID": 41540,
                                "TransactionID": 42038,
                                "OwnerID": "59EA59FE-BD64-4AB8-A43D-FC000C14BF2C",
                                "GlCodeID": 2052,
                                "GlCode": "Web Event",
                                "CampaignID": 3139,
                                "Campaign": "RSVP-4",
                                "PayAmount": 990.0000,
                                "CreatedDate": "2024-10-21T08:20:29.953",
                                "ProductID": -1,
                                "Product": None,
                                "PayTypeID": 181624,
                                "PayType": "Cash"
                            }
                        ],
                        "Attributes": [
                            {
                                "PaymentAttributeID": 3043593,
                                "TransactionID": 42038,
                                "AttributeID": 258313,
                                "Attribute": "Test Branch 1",
                                "ActiveFlag": True,
                                "AttributeValue": None
                            }
                        ]
                    }
            ]
        }
    }

    @property
    def relations(self) -> typing.List[str]:
        return (
            "transaction",
        )

    @pydantic.model_validator(mode='before')
    @classmethod
    def create_sub_models(cls, values: typing.Any) -> typing.Any:
        values['transaction'] = dict.copy(values)
        values['source_data'] = dict.copy(values)

        return values