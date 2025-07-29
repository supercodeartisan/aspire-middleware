# region				-----External Imports-----
from django.db import models
# endregion

# region				-----Raw Transaction Model-----
class RawTransaction(models.Model):
    request_body = models.JSONField()
    
    headers = models.JSONField(
        null=True,
        blank=True
    )

    cookies = models.JSONField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        auto_now=True
    )

    celery_task_uuid = models.UUIDField(
        editable=False,
        unique=True,
        null=True,
        blank=True
    )

    campaign = models.ForeignKey(
        to="campaign.Campaign",
        on_delete=models.CASCADE,
        null=True,
        blank=False
    )

    def __str__(self):
        return f"Transaction {self.pk} - {self.campaign_id}"
# endregion

