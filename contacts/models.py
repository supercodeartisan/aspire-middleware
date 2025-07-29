# region				-----External Imports-----
from django.utils.translation import gettext_lazy as _
from django.db import models
import uuid
# endregion

# region				-----Internal Imports-----
from utils.models import TimeStampedModel
# endregion

# region			  -----Supporting Variables-----
# endregion


class Contact(TimeStampedModel):
    # region              -----Information-----
    vega_id = models.IntegerField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=False
    )

    full_name = models.CharField(
        verbose_name=_("Full Name"),
        max_length=100,
        blank=False,
        null=False
    )

    first_name = models.CharField(
        verbose_name=_("First Name"),
        max_length=100,
        blank=False,
        null=False
    )

    last_name = models.CharField(
        verbose_name=_("Last Name"),
        max_length=100,
        default="",
        blank=True,
        null=True
    )

    email = models.EmailField(
        verbose_name=_("Email"),
        blank=True,
        null=True
    )

    phone = models.CharField(
        verbose_name=_("Mobile phone"),
        max_length=20,
        blank=True,
        null=True
    )
    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("Contact")
        verbose_name_plural = _("Contacts")
    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id}"
    # endregion


class Owner(TimeStampedModel):
    # region              -----Information-----
    id = models.UUIDField(
        verbose_name=_("ID"),
        primary_key=True,
        unique=True,
        default=uuid.uuid4
    )

    vega_id = models.UUIDField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=True
    )
    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("Owner")
        verbose_name_plural = _("Owners")
    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id}"
    # endregion


class Gifter(TimeStampedModel):
    # region              -----Information-----
    vega_id = models.IntegerField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=False
    )
    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("Gifter")
        verbose_name_plural = _("Gifters")
    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id}"
    # endregion


class Supporter(TimeStampedModel):
    # region              -----Information-----
    vega_id = models.IntegerField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=False
    )
    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("Supporter")
        verbose_name_plural = _("Supporters")
    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id}"
    # endregion


class Team(TimeStampedModel):
    # region              -----Information-----
    vega_id = models.IntegerField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=False
    )
    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("Team")
        verbose_name_plural = _("Teams")
    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id}"
    # endregion