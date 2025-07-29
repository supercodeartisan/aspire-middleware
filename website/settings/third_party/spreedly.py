# region                -----External Imports-----
from pydantic_settings import BaseSettings
# endregion

# region                -----Spreedly Settings-----
class SpreedlySettings(BaseSettings):
    base_url: str

    class Config:
        env_prefix = "SPREEDLY_"
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"
# endregion

spreedly_settings = SpreedlySettings()
