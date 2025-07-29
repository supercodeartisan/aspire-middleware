# region				-----External Imports-----
from django.utils.translation import gettext_lazy as _
from django.contrib import admin as django_admin
from utils import admin as utils_admin
# endregion

# region				-----Internal Imports-----
from . import models

# endregion
django_admin.site.register(models.RawVegaWebhook)
# region			  -----Supporting Variables-----
# endregion


@django_admin.register(models.Event)
class EventAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "celery_task_id",
        "transaction",
        "event_type",
        "status",
        "created_at"
    ]

    list_filter = [
        "event_type",
        "status",
        "created_at",
    ]

    search_fields = [
        "id",
        "celery_task_id"
    ]

    ordering = ("-created_at",)
    # endregion


@django_admin.register(models.Transaction)
class TransactionAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "client_name",
        "amount",
        "email",
        "payment_date",
        "updated_at",
        "created_at"
    ]

    fields = [
        "vega_id",
        "client_name",
        "amount",
        "email",
        "in_memory",
        "in_pledge",
        "is_invoice",
        "is_successful",
        "is_supported_led",
        "annual_receipt_no",
        "annual_receipt_date",
        "payment_date",
        "updated_at",
        "created_at"
    ]

    list_filter = [
        "created_at",
    ]

    search_fields = [
        "id",
        "client_name",
        "email"
    ]

    readonly_fields = [
        "updated_at",
        "created_at"
    ]

    ordering = ("-created_at",)
    # endregion


@django_admin.register(models.TransactionStatus)
class TransactionStatusAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "name",
        "created_at"
    ]

    list_filter = [
        "name",
        "created_at",
    ]

    search_fields = [
        "id",
        "name"
    ]

    ordering = ("-id",)
    # endregion


@django_admin.register(models.TransactionAttribute)
class TransactionAttributeAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "attribute_id",
        "value",
        "created_at"
    ]

    list_filter = [
        "created_at",
    ]

    search_fields = [
        "id",
        "attribute_id",
    ]

    ordering = ("-id",)
    # endregion


@django_admin.register(models.PaymentType)
class PaymentTypeAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "name",
        "created_at"
    ]

    list_filter = [
        "created_at",
    ]

    search_fields = [
        "id",
        "name"
    ]

    ordering = ("-id",)
    # endregion


@django_admin.register(models.Pledge)
class PledgeAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "reference",
        "created_at"
    ]

    list_filter = [
        "created_at",
    ]

    search_fields = [
        "id"
    ]

    ordering = ("-id",)
    # endregion


@django_admin.register(models.RecurringPayment)
class RecurringPaymentAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "created_at"
    ]

    list_filter = [
        "created_at",
    ]

    search_fields = [
        "id"
    ]
    
    ordering = ("-created_at",)
    # endregion