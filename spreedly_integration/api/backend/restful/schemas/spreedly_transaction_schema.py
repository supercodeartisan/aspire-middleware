# region				-----External Imports-----
from decimal import Decimal
from typing import Any, List, Dict, Optional
from pydantic import Field, BaseModel
# endregion

# region				-----Internal Imports-----
from .spreedly_webhook_transaction_schema import PaymentMethod
# endregion

# region				-----Spreedly Payload Schemas-----
# endregion


class ResponseModel(BaseModel):
    success: bool
    message: str
    avs_code: Optional[str] = None
    avs_message: Optional[str] = None
    cvv_code: Optional[str] = None
    cvv_message: Optional[str] = None
    pending: bool
    result_unknown: bool
    error_code: Optional[str] = None
    error_detail: Optional[str] = None
    cancelled: bool
    fraud_review: Optional[bool] = None
    created_at: str
    updated_at: str


class ShippingAddress(BaseModel):
    name: Optional[str] = None
    address1: Optional[str] = None
    address2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    country: Optional[str] = None
    phone_number: Optional[str] = None


class BillingAddress(BaseModel):
    name: Optional[str] = None
    address1: Optional[str] = None
    address2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    country: Optional[str] = None
    phone_number: Optional[str] = None


class APIUrlItem(BaseModel):
    referencing_transaction: Optional[List[Any]] = None
    failover_transaction: Optional[List[Any]] = None


class BinMetadata(BaseModel):
    card_brand: Optional[str] = None
    issuing_bank: Optional[str] = None
    card_type: Optional[str] = None
    card_category: Optional[str] = None
    issuing_country_iso_number: Optional[str] = None
    issuing_bank_website: Optional[str] = None
    issuing_bank_phone_number: Optional[str] = None
    max_pan_length: Optional[int] = None
    bin_type: Optional[str] = None
    regulated: Optional[str] = None
    issuing_country_iso_a2_code: Optional[str] = None
    issuing_country_iso_a3_code: Optional[str] = None
    issuing_country_iso_name: Optional[str] = None


class PaymentMethod(BaseModel):
    token: str
    created_at: str
    updated_at: str
    email: Optional[str] = None
    data: Optional[Any] = None
    storage_state: str
    test: bool
    metadata: Optional[Dict[str, Any]] = {}
    callback_url: Optional[str] = None
    last_four_digits: Optional[str] = None
    first_six_digits: Optional[str] = None
    card_type: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    month: Optional[int] = None
    year: Optional[int] = None
    address1: Optional[str] = None
    address2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    country: Optional[str] = None
    phone_number: Optional[str] = None
    company: Optional[str] = None
    full_name: Optional[str] = None
    eligible_for_card_updater: Optional[bool] = None
    shipping_address1: Optional[str] = None
    shipping_address2: Optional[str] = None
    shipping_city: Optional[str] = None
    shipping_state: Optional[str] = None
    shipping_zip: Optional[str] = None
    shipping_country: Optional[str] = None
    shipping_phone_number: Optional[str] = None
    issuer_identification_number: Optional[str] = None
    click_to_pay: Optional[bool] = None
    managed: Optional[bool] = None
    bin_metadata: Optional[BinMetadata] = None
    subscribed_to_mastercard_abu: Optional[bool] = None
    payment_method_type: Optional[str] = None
    errors: Optional[List[Any]] = None
    fingerprint: Optional[str] = None
    verification_value: Optional[str] = None
    number: Optional[str] = None


class TransactionReponse(BaseModel):
    on_test_gateway: bool
    created_at: str
    updated_at: str
    succeeded: bool
    state: str
    token: str
    transaction_type: str
    order_id: Optional[str] = None
    ip: Optional[str] = None
    description: Optional[str] = None
    email: Optional[str] = None
    merchant_name_descriptor: Optional[str] = None
    merchant_location_descriptor: Optional[str] = None
    merchant_profile_key: Optional[str] = None
    gateway_specific_fields: Optional[Any] = None
    gateway_specific_response_fields: Dict[str, Any]
    gateway_transaction_id: Optional[str] = None
    sub_merchant_key: Optional[str] = None
    gateway_latency_ms: Optional[int] = None
    warning: Optional[str] = None
    application_id: Optional[str] = None
    risk_data: Optional[Any] = None
    merchant_metadata: Optional[Any] = None
    customer_data: Optional[Any] = None
    order_data: Optional[Any] = None
    workflow_key: Optional[str] = None
    protection_parameters: Optional[Any] = None
    amount: Optional[int] = None
    local_amount: Optional[int] = None
    currency_code: Optional[str] = None
    retain_on_success: Optional[bool] = None
    payment_method_added: Optional[bool] = None
    smart_routed: Optional[bool] = None
    stored_credential_initiator: Optional[Any] = None
    stored_credential_reason_type: Optional[Any] = None
    stored_credential_alternate_gateway: Optional[Any] = None
    stored_credential_final_payment: Optional[bool] = None
    transaction_metadata: Optional[Dict[str, Any]] = None
    message_key: Optional[str] = None
    message: Optional[str] = None
    gateway_token: Optional[str] = None
    gateway_type: Optional[str] = None
    response: Optional[ResponseModel] = None
    shipping_address: Optional[ShippingAddress] = None
    billing_address: Optional[BillingAddress] = None
    api_urls: Optional[List[APIUrlItem]] = None
    attempt_3dsecure: Optional[bool] = None
    payment_method: Optional[PaymentMethod] = None


class TransactionEnvelope(BaseModel):
    transaction: TransactionReponse


class Gateway(BaseModel):
    token: str
    gateway_type: str
    description: Optional[str] = None
    merchant_profile_key: Optional[str] = None
    sub_merchant_key: Optional[str] = None
    payment_methods: List[str]
    state: str
    created_at: str
    updated_at: str
    name: Optional[str] = None
    characteristics: List[str]
    credentials: List[Any]
    gateway_settings: Dict[str, Any]
    gateway_specific_fields: List[str]
    redacted: bool
    sandbox: bool
    mode: str


class Transaction(BaseModel):
    token: str
    created_at: str
    updated_at: str
    succeeded: bool
    transaction_type: str
    state: str
    gateway: Gateway
    message_key: Optional[str] = None
    message: Optional[str] = None


class TransactionsResponse(BaseModel):
    transactions: List[Transaction]