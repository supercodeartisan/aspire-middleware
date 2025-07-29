# region                -----External Imports-----
import base64
import requests
from requests.auth import HTTPDigestAuth
# endregion

# region                -----Internal Imports-----
from imports.vega.core import mixins


# endregion

# region                -----Supporting Variables-----
# endregion

# region                -----VegaAPIRequester-----
class VegaAPIRequester(mixins.BaseRequester):
    # region            -----Initialization-----
    def __init__(
        self,
        client_id: str,
        client_password: str,
        base_url: str,
    ):
        self.client_password = client_password
        self.session = self.get_session(
            client_id=client_id,
            client_password=client_password
        )

        self.client_id = client_id
        self.base_url = base_url
    # endregion

    # region            -----Supporting Methods-----
    def get_session(
        self,
        client_id: str,
        client_password: str
    ) -> requests.Session:
        self.session = requests.Session()
        self.session.auth = (client_id, client_password)

        return self.session
    # endregion

    # region            -----Public Methods-----
    def send_transaction(
        self,
        transaction_data: dict
    ) -> dict:
        postfix = "/api/Donations"

        return self.make_request(
            parameters={"json": transaction_data},
            base_uri=self.base_url,
            session=self.session,
            default_response={},
            attribute_path=[],
            retry_on_code=429,
            postfix=postfix,
            delay_second=1,
            max_retries=3,
            method="POST",
    )

    def fetch_report_loader(
        self,
        name: str,
        from_date: str,
        to_date: str,
        **additional_parameters
    ) -> dict:
        postfix = "/api/ReportLoader"

        parameters = {
            "ReportName": name,
            "FromDate": from_date,
            "ToDate": to_date,
            **additional_parameters,
        }

        return self.make_request(
            parameters={"params": parameters},
            base_uri=self.base_url,
            session=self.session,
            default_response={},
            attribute_path=[],
            retry_on_code=429,
            postfix=postfix,
            delay_second=1,
            max_retries=3,
            method="GET",
        )
    
    def fetch_query_loader(
        self,
        name: str,
    ) -> dict:
        postfix = "/api/QueryLoader"

        parameters = {
            "QueryName": name
        }

        return self.make_request(
            parameters={"params": parameters},
            base_uri=self.base_url,
            session=self.session,
            default_response={},
            attribute_path=[],
            retry_on_code=429,
            postfix=postfix,
            delay_second=1,
            max_retries=3,
            method="GET",
        )
    # endregion
# endregion
