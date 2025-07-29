# region				-----External Imports-----
from django.db import models
# endregion


class VegaAlert(models.Model):

    transaction = models.ForeignKey(
        "spreedly_integration.Transaction",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text="Which transaction was attempted."
    )

    distribution = models.ForeignKey(
        "spreedly_integration.SpreedlyToVegaAttributesMapping",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text="Which distribution's credentials were used."
    )

    response_status_code = models.IntegerField(
        null=True,
        blank=True,
        help_text="HTTP status code returned from Vega (if any)."
    )

    response_body = models.TextField(
        null=True,
        blank=True,
        help_text="The response text or error message (if any)."
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this alert was created."
    )

    def __str__(self):
        transaction_id = self.transaction.pk if self.transaction else "N/A"
        return (f"VegaAlert(id={self.pk},"
                f" transaction_id={transaction_id},"
                f" status_code={self.response_status_code})")
