from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.timezone import now

from utils.models import TimeStampedModel
# region			  -----Supporting Variables-----
# endregion


class VIPRetentionByDonor(TimeStampedModel):
    # region              -----Information-----
    amount = models.DecimalField(
        verbose_name=_("Amount"),
        decimal_places=2,
        max_digits=12,
        blank=False,
        null=False,
    )

    index = models.PositiveSmallIntegerField(
        verbose_name=_("Data index"),
        blank=False,
        null=False,
    )

    report_date = models.DateField(
        verbose_name=_("Report date"),
        default=now,
        blank=False,
        null=False,
    )
    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("VIP Retention By Donor")
        verbose_name_plural = _("VIP Retention By Donor")
        unique_together = ('index', 'report_date',)
    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.report_date} {self.index} {self.amount}"
    # endregion


class VIPMonthlySales(TimeStampedModel):
    # region              -----Information-----
    in_organization = models.CharField(
        verbose_name=_("In Organisation"),
        max_length=200,
        null=False,
        blank=False,
    )

    entity_id = models.IntegerField(
        verbose_name=_("Entity ID"),
        null=False,
        blank=False,
        db_index=True
    )    

    guid = models.CharField(
        verbose_name=_("GUID"),
        max_length=200,
        null=False,
        blank=False,
    )

    entity_name = models.CharField(
        verbose_name=_("Entity Name"),
        max_length=200,
        null=False,
        blank=False,
    )

    vega_id = models.IntegerField(
        verbose_name=_("EntityID"),
        null=False,
        blank=False,
        db_index=True
    )    

    address1 = models.CharField(
        verbose_name=_("Address1"),
        max_length=200,
        null=True,
        blank=True,
    )

    address2 = models.CharField(
        verbose_name=_("Address2"),
        max_length=200,
        null=True,
        blank=True,
    )

    address3 = models.CharField(
        verbose_name=_("Address3"),
        max_length=200,
        null=True,
        blank=True,
    )

    suburb = models.CharField(
        verbose_name=_("Suburb"),
        max_length=200,
        null=True,
        blank=True,
    )

    city = models.CharField(
        verbose_name=_("City"),
        max_length=200,
        null=True,
        blank=True,
    )

    post_code = models.CharField(
        verbose_name=_("Post Code"),
        max_length=30,
        null=True,
        blank=True,
    )   

    country = models.CharField(
        verbose_name=_("Country"),
        max_length=200,
        null=True,
        blank=True,
    )

    home_phone = models.CharField(
        verbose_name=_("Home Phone"),
        max_length=200,
        null=True,
        blank=True,
    )

    work_phone = models.CharField(
        verbose_name=_("Work Phone"),
        max_length=200,
        null=True,
        blank=True,
    )

    main_phone = models.CharField(
        verbose_name=_("Main Phone"),
        max_length=200,
        null=True,
        blank=True,
    )

    salutation = models.CharField(
        verbose_name=_("Salutation"),
        max_length=200,
        null=True,
        blank=True,
    )

    mobile = models.CharField(
        verbose_name=_("Mobile"),
        max_length=200,
        null=True,
        blank=True,
    )

    region = models.CharField(
        verbose_name=_("Region"),
        max_length=200,
        null=True,
        blank=True,
    )

    start_date = models.DateField(
        verbose_name=_("Start Date"),
        max_length=200,
        null=False,
        blank=False,
    )

    membership_start_date = models.DateField(
        verbose_name=_("Membership Start Date"),
        max_length=200,
        null=True,
        blank=True,
    )

    active_flag = models.BooleanField(
        verbose_name=_("Active Flag"),
        default=True
    )

    supp_id = models.IntegerField(
        verbose_name=_("Supp ID"),
        null=False,
        blank=False
    )    

    entity_guid = models.CharField(
        verbose_name=_("Entity Guid"),
        max_length=200,
        null=False,
        blank=False,
    )

    transaction_id_any = models.IntegerField(
        verbose_name=_("TransactionIDAny1"),
        null=False,
        blank=False
    )

    pay_amount_any = models.DecimalField(
        verbose_name=_("PayAmountAny1"),
        decimal_places=2,
        max_digits=12,
        null=False,
        blank=False,
    )

    attribute_1 = models.CharField(
        verbose_name=_("Attribute1"),
        max_length=200,
        null=False,
        blank=False,
    )

    owner_id = models.CharField(
        verbose_name=_("OwnerID"),
        max_length=200,
        null=False,
        blank=False,
    )

    user_guid = models.CharField(
        verbose_name=_("UserGUID"),
        max_length=200,
        null=True,
        blank=True,
    )

    report_date = models.DateField(
        verbose_name=_("Report date"),
        default=now
    )
    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("VIP Monthly Sale")
        verbose_name_plural = _("VIP Monthly Sales")

    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.entity_id}"
    # endregion