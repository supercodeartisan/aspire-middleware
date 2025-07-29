# region				-----External Imports-----
from django.db import models
from django.utils.translation import gettext as _

# endregion


class EventType(models.TextChoices):
    INSERT = "Insert", _("Insert")
    UPDATE = "Update", _("Update")


class EventStatus(models.TextChoices):
    CREATED = "created", _("Created")
    PARSED = "parsed", _("Parsed")
    ERROR = "error", _("Error")
