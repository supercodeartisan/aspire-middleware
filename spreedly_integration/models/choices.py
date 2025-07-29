# region				-----External Imports-----
from django.db import models
# endregion

class SpreedlyFieldsEnum(models.TextChoices):
    # Order Information
    WC_ORDER_ID = "wc_order_id", "WC Order ID"
    WC_ORDER_KEY = "wc_order_key", "WC Order Key"
    SITE_NAME = "site_name", "Site Name"
    SITE_URL = "site_url", "Site URL"
    ORDER_TYPE = "order_type", "Order Type"

    # Customer Information
    CUSTOMER_ID = "customer_id", "Customer ID"
    CUSTOMER_EMAIL = "customer_email", "Customer Email"
    CUSTOMER_PHONE = "customer_phone", "Customer Phone"
    CUSTOMER_FIRST_NAME = "customer_first_name", "Customer First Name"
    CUSTOMER_LAST_NAME = "customer_last_name", "Customer Last Name"

    # Marketing / UTM Tracking
    UTM_SOURCE = "utm_source", "UTM Source"
    UTM_CAMPAIGN = "utm_campaign", "UTM Campaign"
    UTM_AFFILIATE = "utm_affiliate", "UTM Affiliate"
    UTM_ID = "utm_id", "UTM ID"
    UTM_MEDIUM = "utm_medium", "UTM Medium"
    UTM_CONTENT = "utm_content", "UTM Content"
    UTM_ORDER_ORIGIN = "utm_order_origin", "UTM Order Origin"
    UTM_WEBTRACKER = "utm_webtracker", "UTM Webtracker"

    # Request Context
    HTTP_REFERER = "http_referer", "HTTP Referer"

    # System Fields
    IP = "ip", "IP Address"
    CREATED_AT = "created_at", "Created At"