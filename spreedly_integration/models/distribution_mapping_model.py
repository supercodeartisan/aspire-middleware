# region				-----External Imports-----
from django.db import models
from django.utils import timezone

# endregion

# region				-----Internal Imports-----
from . import choices
# endregion

# region				-----Distribution Mappings Table-----
class SpreedlyToVegaAttributesMapping(models.Model):
    # region                -----Information-----
    attribute_id = models.CharField(
        verbose_name="Attribute ID",
        max_length=100,
        db_index=True,
        blank=False,
        null=True
    )

    attribute_description = models.CharField(
        verbose_name="Attribute Description",
        max_length=255,
        blank=False,
        null=True
    )

    attribute_type_id = models.PositiveIntegerField(
        verbose_name="Attribute Type ID",
        blank=False,
        null=True,
        default=0
    )

    is_payment_attribute = models.BooleanField(
        verbose_name="Is Payment Attribute",
        default=True,
        blank=False,
    )
    # endregion

    # region                   -----Relations-----
    vega_campaign = models.ForeignKey(
        related_name="spreedly_to_vega_mappings",
        verbose_name="Vega Campaign",
        on_delete=models.CASCADE,
        to="campaign.Campaign",
        blank=False,
        null=True
    )
    # endregion

    # region                -----Spreedly Fields-----
    spreedly_transaction_attribute = models.CharField(
        verbose_name="Spreedly Transaction Attribute",
        choices=choices.SpreedlyFieldsEnum.choices,
        max_length=255,
        blank=False,
    )

    # endregion

    created_at = models.DateTimeField(
        verbose_name="Created At",
        default=timezone.now
    )

    updated_at = models.DateTimeField(
        verbose_name="Updated At",
        auto_now=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"Vega Attribute {self.attribute_id} - Spreedly Field {self.spreedly_transaction_attribute}"
        )
# endregion
