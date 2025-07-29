# region				-----External Imports-----
from django.utils.translation import gettext_lazy as _
from django.contrib import admin as django_admin
from utils import admin as utils_admin
# endregion

# region				-----Internal Imports-----
from . import models

# endregion

# region			  -----Supporting Variables-----
# endregion


@django_admin.register(models.Distribution)
class DistributionAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "amount",
    ]

    list_filter = [
        "created_at",
    ]

    search_fields = [
        "id",
    ]

    ordering = (
        "-created_at",
    )
    # endregion


@django_admin.register(models.GeneralLedger)
class GeneralLedgerAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "code",
    ]

    list_filter = [
        "created_at",
    ]

    search_fields = [
        "id",
    ]

    ordering = (
        "-created_at",
    )
    # endregion


@django_admin.register(models.Membership)
class MembershipAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
    ]

    list_filter = [
        "created_at",
    ]
    
    search_fields = [
        "id",
    ]

    ordering = (
        "-created_at",
    )
    # endregion