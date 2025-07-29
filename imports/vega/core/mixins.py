# region				-----External Imports-----
from django.conf import settings
import requests
import logging
import typing
import time


# region		      -----Supporting Variables-----
logger = logging.getLogger(__name__)

LOGGING_ERROR_TEMPLATE = \
    "[{method}] Making requests to: {url} with parameters/body: " + \
    "{data} ended up with status: {status} and response: " + \
    "{response}. {what_to_do_next}."

LOGGING_INFO_TEMPLATE = \
    "[{method}] Making requests to: {url} with parameters/body: " + \
    "{data} for the {retry} time."

LOGGING_KEY_ERROR = \
    "While parsing the structure: {structure}, the " + \
    "attribute: {attribute_path} wasn't found. " + \
    "{what_to_do_next}."
# endregion


class BaseRequester(object):
    def make_request(
        self,
        method: typing.Literal["GET", "POST"],
        default_response: typing.Any,
        attribute_path: typing.List,
        session: requests.Session,
        base_uri: typing.AnyStr,
        postfix: typing.AnyStr,
        parameters: typing.Dict = {},
        headers: typing.Dict = {},
        retry_on_code: int = 429,
        delay_second: int = 500,
        max_retries: int = 5,
    ) -> typing.Any:
        # ? Override session headers, so it can be reusable for any kind
        # ? of requests that we will send to some third-party platforms
        session.headers = headers
        request_to_make = {
            "POST": session.post,
            "GET": session.get,
        }

        for retry in range(1, max_retries + 1):
            if settings.DEBUG:
                logger.info(
                    LOGGING_INFO_TEMPLATE.format(
                        url=base_uri + postfix,
                        data=parameters,
                        method=method,
                        retry=retry
                    )
                )
            
            # ? Make request to the appropriate API with an appropriate
            # ? request method defined by the inputs of the function
            response = request_to_make[method](
                url=base_uri + postfix,
                **parameters
            )
            
            # ? If we catch 'retry_on_code' code in the response
            # ? of some API then we have to wait for some time
            # ? and run the same request again
            if (response.status_code == retry_on_code):
                if settings.DEBUG:
                    logger.error(
                        LOGGING_ERROR_TEMPLATE.format(
                            what_to_do_next=f"Let's wait {delay_second} seconds",
                            status=response.status_code,
                            response=response.text,
                            url=base_uri + postfix,
                            data=parameters,
                            method=method
                        )
                    )
                
                time.sleep(delay_second)
            else:
                # ? Try to parse the response body with .json() method.
                # ? If everything is okay, then we can further process
                # ? the body, else return default response
                try:
                    response_body = response.json()
                    # ? Try to get nested value by its attribute path
                    # ? in the incoming structure, if we can't find
                    # ? such attribute, then log the error
                    # ? and return default response
                    try:
                        root_values = self.get_nested_values(
                            attribute_path=attribute_path,
                            dictionary=response_body,
                        )

                        return root_values
                    except KeyError:
                        if settings.DEBUG:
                            logger.error(
                                LOGGING_KEY_ERROR.format(
                                    what_to_do_next=f"Returning {default_response}",
                                    attribute_path=attribute_path,
                                    structure=response_body
                                )
                            )
                        
                        return default_response
                except requests.JSONDecodeError:
                    if settings.DEBUG:
                        logger.error(
                            LOGGING_ERROR_TEMPLATE.format(
                                what_to_do_next=f"Returning {default_response}",
                                status=response.status_code,
                                response=response.text,
                                url=base_uri + postfix,
                                data=parameters,
                                method=method
                            )
                        )
                    
                    return default_response
        # ? If we reached out the amount of retries, then log
        # ? the error about it and return default response
        else:
            if settings.DEBUG:
                logger.error(
                    LOGGING_ERROR_TEMPLATE.format(
                        what_to_do_next=f"Returning {default_response}",
                        status=response.status_code,
                        response=response.text,
                        url=base_uri + postfix,
                        data=parameters,
                        method=method
                    )
                )
            
            return default_response

    def get_nested_values(
        self,
        attribute_path: typing.List,
        dictionary: typing.Dict,
    ) -> typing.Any:
        # ? Walt through the key inside the attribute_path
        # ? list and try to find out the value
        # ? by the last key in the list
        current_level = dictionary

        for key in attribute_path:
            current_level = current_level[key]
        return current_level
