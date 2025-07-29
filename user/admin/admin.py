# region				-----External Imports-----
from django.utils.translation import gettext_lazy as _
from django.contrib import admin as django_admin
from django.contrib.auth import admin as django_auth_admin
from unfold import admin as unfold_admin, forms as unfold_forms

# endregion

# region				-----Internal Imports-----
from . import forms as user_admin_forms
from .. import models as user_models

# endregion

# region			  -----Supporting Variables-----
# endregion


@django_admin.register(user_models.User)
class UserAdmin(
    django_auth_admin.UserAdmin,
    unfold_admin.ModelAdmin,
):
    # region			     -----Form settings-----
    fieldsets = (
        (
            _("Personal info"),
            {
                "classes": ["tab"],
                "fields": (
                    "first_name",
                    "last_name",
                    "email",
                    "username",
                    "password",
                ),
            },
        ),
        (
            _("Permissions"),
            {
                "classes": ["tab"],
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (
            _("Important dates"),
            {
                "classes": ["tab"],
                "fields": (
                    "last_login",
                    "date_joined",
                ),
            },
        ),
        (
            _("Additional Info"),
            {
                "classes": ["tab"],
                "fields": (
                    "email_verified",
                    "registered_using_social_media",
                ),
            },
        ),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "password1", "password2"),
            },
        ),
    )
    form = user_admin_forms.UserChangeForm
    add_form = unfold_forms.UserCreationForm
    change_password_form = unfold_forms.AdminPasswordChangeForm
    # endregion

    # region			     -----Tables-----
    list_display = [
        "id",
        "username",
        "email",
        "first_name",
        "last_name",
        "email_verified",
        "registered_using_social_media",
        "date_joined",
    ]
    search_fields = [
        "username",
        "email",
        "first_name",
        "last_name",
    ]
    ordering = ("-date_joined",)
    # endregion
