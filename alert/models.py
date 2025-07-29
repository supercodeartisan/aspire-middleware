# region				-----External Imports-----
from django.utils.translation import gettext_lazy as _
from django.db import models
# endregion

# region				-----Internal Imports-----
from utils.models import TimeStampedModel
# endregion

# region			  -----Supporting Variables-----
# endregion


class Alert(TimeStampedModel):
    # region              -----Information-----
    details = models.TextField(
        verbose_name=_("Details"),
        blank=True,
        null=True
    )
    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("Alert")
        verbose_name_plural = _("Alerts")
        default_permissions = ["view"]
    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.id}"
    # endregion