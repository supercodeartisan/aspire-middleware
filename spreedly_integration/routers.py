# region				-----External Imports-----
import fastapi

# endregion

# region				-----Internal Imports-----
from .api.backend.restful.views import router

# endregion

# region			  -----Supporting Variables-----
api_router = fastapi.APIRouter(prefix="/api")
# endregion

api_router.include_router(router)
