# region                -----External Imports-----
import typing
import os
from django.core.management.base import CommandError
# endregion

# region                -----Utilities-----
def resolve_parameter(
    cli_value,
    env_variable_name: str,
    required: bool = False,
    default=None
) -> typing.Any:
    if cli_value is not None:
        return cli_value

    env_value = os.getenv(env_variable_name)

    if env_value is not None:
        return env_value

    if required and default is None:
        raise CommandError(
            f"Parameter '{env_variable_name}' is required but not provided"
            f" in CLI or environment."
        )
    
    return default
# endregion
