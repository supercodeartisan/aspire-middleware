# region				-----External Imports-----
import datetime
import import_export
import import_export.fields
import import_export.widgets
from import_export.resources import ModelResource
from django.conf import settings
from django.utils import timezone
from decimal import Decimal, InvalidOperation

# endregion

# region				-----Internal Imports-----
from . import models
# endregion


# region				-----Django VIPRetentionByDonor Resource-----
class VIPRetentionByDonorResource(
    import_export.resources.ModelResource
):
    def before_import_row(self, row, **kwargs):
        report_date = row.get("report_date")
        if not report_date: return

        parsed_date = datetime.datetime.strptime(report_date, "%b-%y")
        row["report_date"] = parsed_date.replace(day=3).strftime("%Y-%m-%d")
        row["amount"] = str(row["amount"]).replace("$","").replace(",","")

    def skip_row(self, instance, original,
                    row, import_validation_errors=None):
        
        if not instance.index: return True

        return super().skip_row(instance, original, row,
                                import_validation_errors=import_validation_errors)

    class Meta:
        model = models.VIPRetentionByDonor
        clean_model_instances = True
        exclude = ["id", "created_at", "updated_at"]
        import_id_fields = ["index", "report_date"]
        report_skipped = True
# endregion


# region				-----Django VIPMonthlySales Resource-----
class VIPMonthlySalesResource(
    import_export.resources.ModelResource
):
    class Meta:
        model = models.VIPMonthlySales
        clean_model_instances = True
        exclude = ["id", "created_at", "updated_at"]
        import_id_fields = ["entity_id"]
        skip_unchanged = False
        report_skipped = True
# endregion