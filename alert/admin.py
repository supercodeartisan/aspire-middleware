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


@django_admin.register(models.Alert)
class AlertAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "event",
        "created_at"
    ]

    list_filter = [
        "created_at",
    ]

    search_fields = [
        "event_id"
    ]

    ordering = (
        "-created_at",
    )
    # endregion