# region                -----External Imports-----
import os
from dotenv import load_dotenv
from django.core.management.base import BaseCommand, CommandError
# endregion

# region                -----Internal Imports-----
from imports.vega.requester.requester import VegaAPIRequester
from imports.vega.services.database_manager import VegaDatabaseManager
from imports.vega.services.collector import VegaCollector

from .. import schemas
# endregion

# region                -----VegaCollectorService-----
class VegaCollectorService:

    # region            -----Initialization-----
    def __init__(
            self,
            client_id: str,
            client_password: str,
            base_url: str = "https://api-aspire.vega.works",
    ):

        self.client_id = client_id
        self.client_password = client_password
        self.base_url = base_url
        self.requester = None
        self.db_manager = None
        self.collector = None

    # endregion

    # region            -----Dependency Initialization-----
    def initialize_dependencies(self) -> None:
        self.requester = VegaAPIRequester(
            client_id=self.client_id,
            client_password=self.client_password,
            base_url=self.base_url
        )
        self.db_manager = VegaDatabaseManager()
        self.collector = VegaCollector(
            requester=self.requester,
            db_manager=self.db_manager,
        )

    # endregion

    # region            -----Collector Execution-----
    def run_payment_details_collector(
            self,
            campaign: str,
            from_date: str,
            to_date: str,
            campaign_action: str = None,
            product: str = None,
    ) -> None:

        if not self.collector:
            raise RuntimeError(
                "Dependencies are not initialized. Call 'initialize_dependencies' first.")

        try:
            self.collector.collect_report(
                report_name="Payment Detail by Category",
                from_date=from_date,
                to_date=to_date,
                campaign=campaign,
                campaign_action=campaign_action,
                product=product,
            )
        except Exception as e:
            raise CommandError(f"An error occurred during collection: {e}")
        
    def run_vip_query_collector(self) -> list:
        if not self.collector:
            raise RuntimeError(
                "Dependencies are not initialized. Call 'initialize_dependencies' first.")

        try:
            records = self.collector.collect_vip_query()

            self.collector.insert_vip_query_data(records)
        except Exception as e:
            raise CommandError(f"An error occurred during collection: {e}")
    # endregion
# endregion
