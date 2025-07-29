# region				-----External Imports-----
from django.db import models
# endregion


# region				-----Parsed Transaction Model-----
class Transaction(models.Model):
    raw = models.OneToOneField(
        'spreedly_integration.RawTransaction',
        on_delete=models.CASCADE,
        related_name='parsed_spreedly',
        primary_key=True
    )

    detailed_transaction_data = models.JSONField(
        help_text="Detailed transaction data.",
        default=dict,
    )

    # region             -----VEGA Transactions-----
    vega_raw_transaction = models.JSONField(
        help_text="Raw Vega transaction data.",
        default=dict,
        blank=True,
        null=True,
    )
    # endregion

    def __str__(self):
        return f"Parsed TX raw_id={self.raw_id}"
# endregion
