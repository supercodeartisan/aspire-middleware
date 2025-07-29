# region				-----External Imports-----
from django.utils.translation import gettext_lazy as _
from django.db import models
# endregion

# region				-----Internal Imports-----
from . import choices
from utils.models import TimeStampedModel


# endregion

# region			  -----Supporting Variables-----
# endregion


class Event(TimeStampedModel):
    # region              -----Information-----
    vega_id = models.IntegerField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=False
    )

    event_type = models.CharField(
        verbose_name=_("Type"),
        max_length=20,
        choices=choices.EventType.choices,
        blank=False,
        null=False
    )

    celery_task_id = models.UUIDField(
        verbose_name=_("Celery Task ID"),
        blank=True,
        null=True
    )

    status = models.CharField(
        verbose_name=_("Status"),
        max_length=20,
        choices=choices.EventStatus.choices,
        blank=False,
        null=False
    )

    source_data = models.JSONField(
        verbose_name=_("JSON initial payload value"),
        blank=True,
        null=True
    )
    # endregion

    # region			  -----Relation-----
    transaction = models.ForeignKey(
        to="transactions.Transaction",
        on_delete=models.CASCADE,
        related_name="event",
        verbose_name=_("Transaction"),
        null=True
    )

    alert = models.OneToOneField(
        to="alert.Alert",
        on_delete=models.SET_NULL,
        related_name="event",
        verbose_name=_("Alert"),
        null=True
    )

    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("Event")
        verbose_name_plural = _("Events")

    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id}"
    # endregion


class Transaction(TimeStampedModel):
    # region              -----Information-----
    vega_id = models.IntegerField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=True
    )

    client_name = models.CharField(
        verbose_name=_("Client Name"),
        max_length=150,
        blank=False,
        null=False
    )

    amount = models.FloatField(
        verbose_name=_("Amount"),
        blank=False,
        null=False
    )

    email = models.EmailField(
        verbose_name=_("Email"),
        blank=True,
        null=True
    )

    in_memory = models.BooleanField(
        verbose_name=_("In memory"),
        null=False
    )

    in_pledge = models.BooleanField(
        verbose_name=_("In pledge"),
        null=False
    )

    is_invoice = models.BooleanField(
        verbose_name=_("In invoice"),
        null=False
    )

    is_successful = models.BooleanField(
        verbose_name=_("In successful"),
        null=False
    )

    is_supported_led = models.BooleanField(
        verbose_name=_("In supported led"),
        null=False
    )

    annual_receipt_no = models.CharField(
        verbose_name=_("Annual receipt no"),
        max_length=20,
        blank=True,
        null=True
    )

    annual_receipt_date = models.DateTimeField(
        verbose_name=_("Annual receipt date"),
        blank=True,
        null=True
    )

    payment_date = models.DateTimeField(
        verbose_name=_("Payment date"),
        blank=False,
        null=False
    )
    # endregion

    # region			  -----Relation-----
    owner = models.ForeignKey(
        to="contacts.Owner",
        on_delete=models.SET_NULL,
        related_name="transactions",
        verbose_name=_("Owner"),
        null=True,
    )

    status = models.ForeignKey(
        to="transactions.TransactionStatus",
        on_delete=models.SET_NULL,
        related_name="transactions",
        verbose_name=_("Status"),
        null=True,
    )

    recurring_payment = models.ForeignKey(
        to="transactions.RecurringPayment",
        on_delete=models.SET_NULL,
        related_name="transactions",
        verbose_name=_("Recurring payment"),
        null=True,
    )

    membership = models.ForeignKey(
        to="distribution.Membership",
        on_delete=models.SET_NULL,
        related_name="transactions",
        verbose_name=_("Membership"),
        null=True,
    )

    gifter = models.ForeignKey(
        to="contacts.Gifter",
        on_delete=models.SET_NULL,
        related_name="transactions",
        verbose_name=_("Gifter"),
        null=True,
    )

    supporter = models.ForeignKey(
        to="contacts.Supporter",
        on_delete=models.SET_NULL,
        related_name="transactions",
        verbose_name=_("Supporter"),
        null=True,
    )

    team = models.ForeignKey(
        to="contacts.Team",
        on_delete=models.SET_NULL,
        related_name="transactions",
        verbose_name=_("Team"),
        null=True,
    )

    pledge = models.ForeignKey(
        to="transactions.Pledge",
        on_delete=models.SET_NULL,
        related_name="transactions",
        verbose_name=_("Pledge"),
        null=True,
    )

    contact = models.ForeignKey(
        to="contacts.Contact",
        on_delete=models.SET_NULL,
        related_name="transactions",
        verbose_name=_("Contact"),
        null=True,
    )

    attributes = models.ManyToManyField(
        to="transactions.TransactionAttribute",
        related_name="transactions",
        verbose_name=_("Attributes"),
    )

    org_id = models.CharField(
        verbose_name=_("Organization ID"),
        max_length=50,
        blank=True,
        null=True
    )

    first_name = models.CharField(
        verbose_name=_("First Name"),
        max_length=100,
        blank=True,
        null=True
    )

    last_name = models.CharField(
        verbose_name=_("Last Name"),
        max_length=100,
        blank=True,
        null=True
    )

    mobile = models.CharField(
        verbose_name=_("Mobile Number"),
        max_length=20,
        blank=True,
        null=True
    )

    campaign_header = models.CharField(
        verbose_name=_("Campaign Header"),
        max_length=255,
        blank=True,
        null=True
    )

    campaign = models.CharField(
        verbose_name=_("Campaign"),
        max_length=255,
        blank=True,
        null=True
    )

    category = models.CharField(
        verbose_name=_("Category"),
        max_length=100,
        blank=True,
        null=True
    )

    payment_branch = models.CharField(
        verbose_name=_("Payment Branch"),
        max_length=100,
        blank=True,
        null=True
    )

    pg_reference = models.CharField(
        verbose_name=_("PG Reference"),
        max_length=255,
        blank=True,
        null=True
    )

    cc_token = models.CharField(
        verbose_name=_("Card Token"),
        max_length=255,
        blank=True,
        null=True
    )

    ###end of added fields
    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("Transaction")
        verbose_name_plural = _("Transactions")

    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id} {self.client_name} {self.created_at}"
    # endregion


class TransactionStatus(TimeStampedModel):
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
        verbose_name = _("Transaction Status")
        verbose_name_plural = _("Transaction Statuses")

    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id} {self.name}"
    # endregion


class TransactionAttribute(TimeStampedModel):
    # region              -----Information-----
    vega_id = models.IntegerField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=False
    )

    attribute_id = models.IntegerField(
        verbose_name=_("Attribute ID"),
        blank=False,
        null=False
    )

    active_flag = models.BooleanField(
        verbose_name=_("Actibe flag"),
        null=False
    )

    value = models.CharField(
        verbose_name=_("Value"),
        max_length=100,
        blank=True,
        null=True
    )

    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("Transaction Attribute")
        verbose_name_plural = _("Transaction Attributes")

    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id}"
    # endregion


class PaymentType(TimeStampedModel):
    # region              -----Information-----
    vega_id = models.IntegerField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=True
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
        verbose_name = _("Payment Type")
        verbose_name_plural = _("Payment Types")

    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id} {self.name}"
    # endregion


class Pledge(TimeStampedModel):
    # region              -----Information-----
    vega_id = models.IntegerField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=False
    )

    reference = models.TextField(
        verbose_name=_("Reference"),
        blank=False,
        null=False
    )

    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("Pledge")
        verbose_name_plural = _("Pledges")

    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id}"
    # endregion


class RecurringPayment(TimeStampedModel):
    # region              -----Information-----
    vega_id = models.IntegerField(
        verbose_name=_("Vega ID"),
        unique=True,
        db_index=True,
        null=True
    )

    # endregion

    # region              -----Metas-----
    class Meta:
        verbose_name = _("Recurring Payment")
        verbose_name_plural = _("Recurring Payments")

    # endregion

    # region         -----Default Methods-----
    def __str__(self) -> str:
        return f"{self.vega_id}"
    # endregion


class RawVegaWebhook(TimeStampedModel):
    request_body = models.JSONField()

    headers = models.JSONField()
    
    cookies = models.JSONField(
        null=True,
        blank=True
    )

    celery_task_uuid = models.UUIDField(
        editable=False,
        unique=True,
        null=True,
        blank=True
    )
