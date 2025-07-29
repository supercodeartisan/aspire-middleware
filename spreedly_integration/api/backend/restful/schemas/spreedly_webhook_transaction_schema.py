# region				-----External Imports-----
from typing import List
from pydantic import BaseModel, Field
# endregion

# region				-----Internal Imports-----
# endregion

# region				-----Spreedly Webhook Payload Schemas-----
class PaymentMethod(BaseModel):
    token: str
    created_at: str
    updated_at: str
    email: str | None = None
    data: dict | None = None
    storage_state: str
    test: bool
    metadata: dict | None = None
    callback_url: str | None = None
    last_four_digits: str
    first_six_digits: str
    card_type: str
    first_name: str
    last_name: str
    month: int
    year: int
    address1: str | None = None
    address2: str | None = None
    city: str | None = None
    state: str | None = None
    zip: str | None = None
    country: str | None = None
    phone_number: str | None = None
    company: str | None = None
    full_name: str
    eligible_for_card_updater: bool
    shipping_address1: str | None = None
    shipping_address2: str | None = None
    shipping_city: str | None = None
    shipping_state: str | None = None
    shipping_zip: str | None = None
    shipping_country: str | None = None
    shipping_phone_number: str | None = None
    payment_method_type: str
    errors: List = Field(default_factory=list)
    fingerprint: str
    verification_value: str
    number: str


class SignedData(BaseModel):
    signature: str
    fields: str
    algorithm: str


class Transaction(BaseModel):
    token: str
    created_at: str
    updated_at: str
    succeeded: bool
    transaction_type: str
    state: str
    account_key: str
    environment_key: str
    message_key: str
    message: str
    payment_method: PaymentMethod
    signed: SignedData


class TransactionsResponse(BaseModel):
    transactions: List[Transaction]
# endregion
