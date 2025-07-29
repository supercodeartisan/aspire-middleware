# region				-----External Imports-----
from django.contrib import admin as django_admin
from unfold import admin as unfold_admin
from utils import admin as utils_admin
# endregion

# region				-----Internal Imports-----
from . import models
# endregion

@django_admin.register(models.Transaction)
class TransactionAdmin(utils_admin.OnlyViewAdmin):
    pass

@django_admin.register(models.RawTransaction)
class RawTransactionAdmin(utils_admin.OnlyViewAdmin):
    pass

@django_admin.register(models.SpreedlyToVegaAttributesMapping)
class SpreedlyToVegaAttributesMappingAdmin(unfold_admin.ModelAdmin):
    list_display = (
        "attribute_id",
        "attribute_description",
        "attribute_type_id",
        "is_payment_attribute",
        "vega_campaign",
        "spreedly_transaction_attribute",
        "created_at",
        "updated_at",
    )

    search_fields = (
        "attribute_id",
        "attribute_description",
        "spreedly_transaction_attribute",
        "vega_campaign__name",
    )


@django_admin.register(models.VegaAlert)
class VegaAlertAdmin(utils_admin.OnlyViewAdmin):
    list_display = (
        "id",
        "transaction",
        "distribution",
        "response_status_code",
        "created_at",
    )
    
    search_fields = ("transaction__pk", "distribution__gateway_token")