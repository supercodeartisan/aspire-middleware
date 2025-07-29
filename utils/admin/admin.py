# region				-----External Imports-----
from django.contrib import admin as django_admin
from django.conf import settings
from django.contrib.sites import models as django_sites_models
from django.contrib.auth import models as django_auth_models
from django.contrib.auth.admin import GroupAdmin
from django_celery_results import admin as django_celery_admin
from unfold import admin as unfold_admin
# endregion

# region				-----Internal Imports-----
# endregion


django_admin.site.unregister(django_sites_models.Site)
django_admin.site.unregister(django_auth_models.Group)
django_admin.site.unregister(django_celery_admin.TaskResult)
django_admin.site.unregister(django_celery_admin.GroupResult)

@django_admin.register(django_auth_models.Group)
class GroupsAdmin(unfold_admin.ModelAdmin, GroupAdmin): ...


@django_admin.register(django_celery_admin.TaskResult)
class TaskResultAdmin(unfold_admin.ModelAdmin, django_celery_admin.TaskResultAdmin): ...


@django_admin.register(django_celery_admin.GroupResult)
class GroupResultAdmin(unfold_admin.ModelAdmin, django_celery_admin.GroupResultAdmin): ...


class OnlyViewAdmin(unfold_admin.ModelAdmin):
    # region			     -----Permissions-----
    def has_add_permission(self, request, obj=None):
        return True

    def has_change_permission(self, request, obj=None):
        return True

    def has_delete_permission(self, request, obj=None):
        return True
    # endregion