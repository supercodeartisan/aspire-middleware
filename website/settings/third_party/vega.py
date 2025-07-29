# region                -----External Imports-----
from pydantic_settings import BaseSettings
# endregion

# region                -----Spreedly Settings-----
class VegaSettings(BaseSettings):
    client_id: str = ""
    client_password: str = ""
    donations_url: str = ""
    secret_token: str = ""

    class Config:
        env_prefix = "VEGA_"
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"
# endregion

vega_settings = VegaSettings()

