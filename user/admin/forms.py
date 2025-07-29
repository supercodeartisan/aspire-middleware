# region				-----External Imports-----
from django import forms
from unfold import forms as unfold_forms

# endregion

# region				-----Internal Imports-----
from .. import models as user_models

# endregion


# ? override base user change form to get rid of exception if no username
class UserChangeForm(unfold_forms.UserChangeForm):
    class Meta:
        model = user_models.User
        fields = "__all__"
