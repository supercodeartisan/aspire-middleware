# region				-----External Imports-----
from django.utils.translation import gettext_lazy as _
from django.contrib import admin as django_admin
from utils import admin as utils_admin
# endregion

# region				-----Internal Imports-----
from . import models

# endregion

# region			  -----Supporting Variables-----
# endregion


@django_admin.register(models.Contact)
class ContactAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "first_name",
        "last_name",
        "email",
        "phone",
        "created_at"
    ]

    list_filter = [
        "created_at",
    ]

    search_fields = [
        "id",
        "first_name",
        "last_name"
    ]

    ordering = (
        "-created_at",
    )
    # endregion


@django_admin.register(models.Owner)
class OwnerAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "created_at"
    ]

    list_filter = [
        "created_at",
    ]

    search_fields = [
        "id"
    ]

    ordering = (
        "-created_at",
    )
    # endregion


@django_admin.register(models.Gifter)
class GifterAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "created_at"
    ]

    list_filter = [
        "created_at",
    ]

    search_fields = [
        "id"
    ]

    ordering = (
        "-created_at",
    )
    # endregion


@django_admin.register(models.Supporter)
class SupporterAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "created_at"
    ]

    list_filter = [
        "created_at",
    ]

    search_fields = [
        "id"
    ]

    ordering = (
        "-created_at",
    )
    # endregion


@django_admin.register(models.Team)
class TeamAdmin(utils_admin.OnlyViewAdmin):
    # region			     -----Tables-----
    list_display = [
        "id",
        "created_at"
    ]

    list_filter = [
        "created_at",
    ]

    search_fields = [
        "id"
    ]
    
    ordering = (
        "-created_at",
    )
    # endregion