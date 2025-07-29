# region				-----External Imports-----
from django.utils.translation import gettext_lazy as _
from django.db import models
# endregion

# region				-----Internal Imports-----
from utils.models import TimeStampedModel
# endregion

# region			  -----Supporting Variables-----
# endregion


class Product(TimeStampedModel):
    # region              -----Information-----
    vega_id = models.IntegerField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=False
    )

    name = models.CharField(
        verbose_name=_("Name"),
        max_length=50,
        blank=False,
        null=False
    )
    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("Product")
        verbose_name_plural = _("Products")
    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id} {self.name}"
    # endregion