# region                -----External Imports-----
from dotenv import load_dotenv
from django.core.management.base import BaseCommand, CommandError
# endregion

# region                -----Internal Imports-----
from imports.vega.services.collector_service import VegaCollectorService
from imports.vega.core.utils import resolve_parameter
# endregion

# region                -----Django Management Command-----
class Command(BaseCommand):
    # region            -----Command Metadata-----
    help = "Run the Vega Collector with parameters from CLI or environment"
    # endregion

    # region            -----Argument Parsing-----
    def add_arguments(self, parser):
        parser.add_argument(
            "--campaign",
            type=str, 
            required=False,
            help="Campaign name (optional, will use ENV if not provided)"
        )

        parser.add_argument(
            "--from_date", 
            type=str, required=False,
            help="Start date (YYYY-MM-DD) (optional, will use ENV if not provided)"
        )

        parser.add_argument(
            "--to_date",
            type=str, required=False,
            help="End date (YYYY-MM-DD) (optional, will use ENV if not provided)"
        )

        parser.add_argument(
            "--campaign_action",
            type=str, required=False,
            help="Optional campaign action (CLI overrides ENV)"
        )

        parser.add_argument(
            "--product", 
            type=str, 
            required=False,
            help="Optional product name (CLI overrides ENV)"
        )
    # endregion

    # region            -----Command Execution-----
    def handle(self, *args, **options):
        # Load environment variables
        load_dotenv()

        # Resolve required parameters
        campaign = resolve_parameter(options.get("campaign"), "VEGA_CAMPAIGN", required=True)
        from_date = resolve_parameter(options.get("from_date"), "VEGA_FROM_DATE", required=True)
        to_date = resolve_parameter(options.get("to_date"), "VEGA_TO_DATE", required=True)

        # Resolve optional parameters
        campaign_action = resolve_parameter(options.get("campaign_action"), "VEGA_CAMPAIGN_ACTION")
        product = resolve_parameter(options.get("product"), "VEGA_PRODUCT")

        # Get sensitive credentials from ENV (only ENV for security reasons)
        client_id = resolve_parameter(None, "VEGA_CLIENT_ID", required=True)
        client_password = resolve_parameter(None, "VEGA_CLIENT_PASSWORD", required=True)
        base_url = resolve_parameter(None, "VEGA_BASE_URL", default="https://api-aspire.vega.works")

        try:
            service = VegaCollectorService(client_id, client_password, base_url)
            service.initialize_dependencies()

            service.run_payment_details_collector(
                campaign=campaign,
                from_date=from_date,
                to_date=to_date,
                campaign_action=campaign_action,
                product=product,
            )

            self.stdout.write(
                self.style.SUCCESS("VegaCollector completed successfully!")
            )

        except Exception as e:
            raise CommandError(
                f"An error occurred while running the collector: {e}"
            )
    # endregion
# endregion