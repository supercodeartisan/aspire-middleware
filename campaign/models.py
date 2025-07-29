# region				-----External Imports-----
from django_cryptography.fields import encrypt
from django.utils.translation import gettext_lazy as _
from django.db import models
# endregion

# region				-----Internal Imports-----
from utils.models import TimeStampedModel
# endregion

# region			  -----Supporting Variables-----
# endregion


class Campaign(TimeStampedModel):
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

    # region              -----API Information-----
    api_url = models.URLField(
        help_text=_("Example: https://api-signoff.vega.works"),
        verbose_name=_("API URL"),
        max_length=1000,
        blank=False,
        null=True,
    )

    client_id = encrypt(
        models.CharField(
            verbose_name=_("Client ID"),
            max_length=500,
            blank=False,
            null=True
        )
    )

    client_secret = encrypt(
        models.CharField(
            verbose_name=_("Client Secret"),
            max_length=500,
            blank=False,
            null=True
        )
    )

    widget_id = models.IntegerField(
        verbose_name=_("Widget ID"),
        blank=False,
        null=True
    )

    category_id = models.IntegerField(
        verbose_name=_("Category ID"),
        blank=False,
        null=True
    )

    pay_type_id = models.CharField(
        verbose_name=_("Pay Type ID"),
        max_length=100,
        blank=False,
        null=True
    )

    spreedly_environment_key = models.CharField(
        verbose_name=_("Spreedly Environment Key"),
        max_length=500,
        blank=False,
        null=True
    )

    spreedly_environment_secret = encrypt(
        models.CharField(
            verbose_name=_("Spreedly Environment Secret"),
            max_length=500,
            blank=False,
            null=True
        )
    )

    spreedly_gateway_tokens = models.TextField(
        verbose_name=_("Spreedly Gateway Tokens"),
        blank=True,
        null=True,
        help_text=_("Each token should be set in a new line.")
    )
    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("Campaign")
        verbose_name_plural = _("Campaigns")
    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id} {self.name}"
    # endregion