# region				-----External Imports-----
from django.utils.translation import gettext_lazy as _
from django.db import models
# endregion

# region				-----Internal Imports-----
from utils.models import TimeStampedModel
# endregion

# region			  -----Supporting Variables-----
# endregion


class Distribution(TimeStampedModel):
    # region              -----Information-----
    vega_id = models.IntegerField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=False
    )

    amount = models.FloatField(
        verbose_name=_("Amount"),
        blank=False,
        null=False
    )
    # endregion

    # region			  -----Relation-----
    transaction = models.ForeignKey(
        to="transactions.Transaction",
        on_delete=models.CASCADE,
        related_name="distributions",
        verbose_name=_("Transaction"),
        null=False,
    )

    payment_type = models.ForeignKey(
        to="transactions.PaymentType",
        on_delete=models.SET_NULL,
        related_name="distributions",
        verbose_name=_("Payment type"),
        null=True,
    )

    owner = models.ForeignKey(
        to="contacts.Owner",
        on_delete=models.SET_NULL,
        related_name="distributions",
        verbose_name=_("Owner"),
        null=True,
    )

    general_ledger = models.ForeignKey(
        to="distribution.GeneralLedger",
        on_delete=models.SET_NULL,
        related_name="distributions",
        verbose_name=_("General Ledger"),
        null=True,
    )

    campaign = models.ForeignKey(
        to="campaign.Campaign",
        on_delete=models.SET_NULL,
        related_name="distributions",
        verbose_name=_("Campaign"),
        null=True,
    )

    product = models.ForeignKey(
        to="product.Product",
        on_delete=models.SET_NULL,
        related_name="distributions",
        verbose_name=_("Product"),
        null=True,
    )
    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("Distribution")
        verbose_name_plural = _("Distributions")
    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id} {self.amount}"
    # endregion


class GeneralLedger(TimeStampedModel):
    # region              -----Information-----
    vega_id = models.IntegerField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=False
    )

    code = models.CharField(
        verbose_name=_("Code"),
        max_length=20,
        blank=False,
        null=False
    )
    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("General Ledger")
        verbose_name_plural = _("General Ledgers")
    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id} {self.code}"
    # endregion


class Membership(TimeStampedModel):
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
        verbose_name = _("Membership")
        verbose_name_plural = _("Memberships")
    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id}"
    # endregion