# region				-----External Imports-----
from django.utils.translation import gettext_lazy as _
from django.contrib import admin as django_admin
from import_export import admin as ie_admin, formats as ie_formats
from utils import admin as utils_admin
from unfold import decorators as unfold_decorators
from unfold.contrib.import_export.forms import ImportForm, ExportForm
# endregion

# region				-----Internal Imports-----
from . import models, resources
# endregion

# region			  -----Supporting Variables-----
# endregion


@django_admin.register(models.VIPRetentionByDonor)
class VIPRetentionByDonorAdmin(
    ie_admin.ImportExportModelAdmin,
    utils_admin.OnlyViewAdmin
):
    # region 			     -----Import Export-----  
    resource_classes = [resources.VIPRetentionByDonorResource]
    formats = [ie_formats.base_formats.XLSX]
    import_form_class = ImportForm
    export_form_class = ExportForm
    skip_import_confirm = True             
    # endregion

    # region			     -----Tables-----
    list_display = [
        "report_date",
        "index",
        "amount"
    ]
    ordering = ("-created_at",)
    # endregion


@django_admin.register(models.VIPMonthlySales)
class VIPMonthlySalesAdmin(
    ie_admin.ImportExportModelAdmin,
    utils_admin.OnlyViewAdmin
):
    # region 			     -----Import Export-----  
    resource_classes = [resources.VIPMonthlySalesResource]
    formats = [ie_formats.base_formats.XLSX]
    import_form_class = ImportForm
    export_form_class = ExportForm
    skip_import_confirm = True             
    # endregion

    # region			     -----Tables-----
    list_display = [
        "entity_id",
        "in_organization",
        "guid",
        "entity_name",
        "start_date",
        "attribute_1",
        "report_date"
    ]
    ordering = ("-created_at",)
    # endregion