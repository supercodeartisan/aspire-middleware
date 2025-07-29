# region                -----External Imports-----
import datetime
import pydantic
import typing
# endregion

# region                -----Internal Imports-----
from imports.vega.requester.requester import VegaAPIRequester
from imports.vega.services.database_manager import VegaDatabaseManager
from imports.vega.core.logger import logger

from .. import schemas
from vega import models as vega_models
# endregion

# region                -----Supporting Variables-----
REQUEST_TYPE = typing.Literal["query", "report"]

SubModel = typing.TypeVar('SubModel', bound=pydantic.BaseModel)
# endregion

# region                -----VegaCollector-----
class VegaCollector:

    # region            -----Initialization-----
    def __init__(
            self,
            requester: VegaAPIRequester,
            db_manager: VegaDatabaseManager
    ):
        self.requester = requester
        self.database_manager = db_manager

    # endregion

    # region            -----Public Methods-----
    def collect_report(
            self,
            report_name: str,
            from_date: str,
            to_date: str,
            campaign: str,
            campaign_action: str = None,
            product: str = None
    ) -> None:
        logger.info(f"Collecting report: {report_name}, campaign: {campaign}")

        responses = self._fetch_data(
            report_name=report_name,
            from_date=from_date,
            to_date=to_date,
            campaign=campaign,
            campaign_action=campaign_action,
            product=product
        )

        if not responses:
            logger.warning("No data received to process.")
            return
        
        validated_records = self._validate_data(
            responses,
            schemas.PaymentRecord
        )

        if not validated_records:
            logger.warning("No valid data to insert.")
            return

        self._insert_report_data(validated_records)

    def collect_vip_query(
        self
    ) -> None:
        logger.info(f"Collecting query: VIP Monthly Sales Query Counts")

        responses = self._fetch_data(
            name="VIP Monthly Sales Query Counts",
            request_type="query"
        )

        if not responses:
            logger.warning("No data received to process.")
            return
        
        validated_records = self._validate_data(
            responses,
            schemas.VIPMonthlySalesScheme
        )

        logger.info(f"Collecting query: Validated {len(validated_records)}")

        return validated_records
    # endregion

    # region            -----Private Methods-----
    def _fetch_data(
            self,
            name: str,
            request_type: REQUEST_TYPE = "report",
            from_date: str = None,
            to_date: str = None,
            campaign: str = None,
            campaign_action: str = None,
            product: str = None
    ) -> list:
        method = self.requester.fetch_report_loader \
            if request_type == "report" \
            else self.requester.fetch_query_loader
        
        params = {
            "name": name
        }

        if request_type == "report":
            params.update({
                "from_date": from_date,
                "to_date": to_date,
                "campaign": campaign,
                "campaign_action": campaign_action,
                "product": product
            })

        try:
            responses = method(**params)
            logger.info(f"Fetched {len(responses)} records from API.")
            return responses
        except Exception as e:
            logger.error(f"Error during data fetching: {e}")
            return []

    def _validate_data(
        self,
        data: list,
        model: SubModel
    ) -> list[SubModel]:        
        validated_records: list[SubModel] = []

        for record in data:
            try:
                validated_record = model(**record)
                validated_records.append(validated_record)
            except pydantic.ValidationError as e:
                logger.warning(
                    f"Validation failed for record: {record}. "
                    f"Errors: {e}"
                )

        return validated_records

    def _insert_report_data(
            self,
            data: list
    ) -> None:
        try:
            self.database_manager.insert_data(data)
            logger.info(f"Inserted {len(data)} records into the database.")
        except Exception as e:
            logger.error(f"Error during database insertion: {e}")

    def insert_vip_query_data(
            self,
            data: list[schemas.VIPMonthlySalesScheme]
    ) -> None:
        
        vega_models.VIPMonthlySales.objects.filter(
            report_date=datetime.date.today()
        ).all().delete()

        for record in data:
            if "VIP ACQ " in record.attribute_1:
                record.attribute_1 = record.attribute_1.replace("VIP ACQ ","")

            record.attribute_1 = record.attribute_1.strip()

            try:
                vega_models.VIPMonthlySales.objects.create(
                    **record.model_dump()
                )
            except Exception as e:
                logger.error(f"Error during database insertion: {e}")
    # endregion
# endregion
