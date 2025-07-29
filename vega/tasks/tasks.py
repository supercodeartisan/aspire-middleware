# region				-----External Imports-----
import celery
import datetime
import logging
from dateutil.relativedelta import relativedelta
from django.db import models as django_models
# endregion

# region				-----Internal Imports-----
from .. import models

from imports.vega.services.collector_service import VegaCollectorService
from website.settings import vega_settings
# endregion

# region			  -----Supporting Variables-----
logger = logging.getLogger(__name__)
# endregion


@celery.shared_task(name="import_monthly_sales_report")
def import_monthly_sales_report():
    # Import data from VEGA
    service = VegaCollectorService(client_id=vega_settings.client_id, client_password=vega_settings.client_password)
    service.initialize_dependencies()
    service.run_vip_query_collector()

    # Aggregate report from VEGA data to report table
    start_date = datetime.date(2021, 8, 3)
    target_date = datetime.date.today()

    target_month_index = (target_date.year - start_date.year) * 12 + (target_date.month - start_date.month) + 1

    if target_date.day >= start_date.day:
        target_month_index += 1

    monthly_sales = (
        models.VIPMonthlySales.objects
        .filter(report_date=target_date)
        .values('attribute_1')                      # Group by month
        .annotate(total_amount=django_models.Sum('pay_amount_any')) # Sum amount per month
        .order_by('attribute_1')
    )
    
    formated_data = {
        datetime.datetime.strptime(month_data["attribute_1"], "%B %y").strftime("%Y-%m"): month_data["total_amount"]
        for month_data in monthly_sales
    }

    for index in range(0, target_month_index):
        index_date = (start_date + relativedelta(months=index)).replace(day=3)
        report_index = target_month_index - index

        amount = formated_data.get(index_date.strftime("%Y-%m"), 0)

        models.VIPRetentionByDonor.objects.update_or_create(
            index=report_index,
            report_date=index_date,
            defaults={
                "amount": amount
            }
        )