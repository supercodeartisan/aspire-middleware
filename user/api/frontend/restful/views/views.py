# region				-----External Imports-----
import typing
import fastapi
import fastapi_pagination
from fastapi import security as fastapi_security
from fastapi_restful.cbv import cbv
from utils.api import service as utils_api_service
from utils.api import views as utils_api_views


# endregion

# region				-----Internal Imports-----
from .. import schemas
from .. import service
from ..... import models

# endregion

# region			  -----Supporting Variables-----
user_service = service.UserService()
# endregion

user_router = fastapi.APIRouter(prefix="/user", tags=["user"])


@user_router.post("/token", response_model=schemas.AccesTokenResponseSchema)
async def token(
    form_data: typing.Annotated[
        fastapi_security.OAuth2PasswordRequestForm,
        fastapi.Depends(),
    ]
):
    return await user_service.get_auth_tokens(form_data=form_data)


@user_router.post(
    path="/token/refresh", response_model=schemas.RefreshTokenResponseSchema
)
async def refresh_token(token_data: schemas.RefreshTokenInputSchema):
    return await user_service.refresh_token(token_data=token_data)


@user_router.post(path="/google", response_model=schemas.AccesTokenResponseSchema)
async def google(token_data: schemas.GoogleInputSchema):
    return await user_service.authenticate_with_google(token_data=token_data)


@user_router.post(
    path="/",
    response_model=schemas.ReadUserSchema,
    status_code=fastapi.status.HTTP_201_CREATED,
)
async def register(user_data: schemas.RegistrationUserSchema):
    return await user_service.register(data=user_data)


@user_router.post(
    path="/email/confirm/",
    status_code=fastapi.status.HTTP_201_CREATED,
)
async def send_confirm_email(user_data: schemas.BaseUserSchema):
    return await user_service.send_confirm_email(user_data=user_data)


@user_router.post(
    path="/password/reset/confirm/",
    status_code=fastapi.status.HTTP_201_CREATED,
)
async def confirm_password_reset(user_data: schemas.BaseUserSchema):
    return await user_service.confirm_password_reset(user_data=user_data)


@user_router.post(path="/email/change", response_model=schemas.ReadUserSchema)
async def change_email(token: str):
    return await user_service.change_email(token=token)


@cbv(user_router)
class UsersView(utils_api_views.APIViewMixin):
    queryset = models.User.objects

    user: typing.Type[models.User] = fastapi.Depends(utils_api_service.get_current_user)

    @user_router.get(path="/", response_model=schemas.ReadUserSchema)
    async def get_current_user(self):
        return await self.get_object(self.user.id)

    @user_router.get(
        path="/list",
        response_model=fastapi_pagination.Page[schemas.ReadUserSchema],
    )
    async def get_list_of_users(self):
        return await utils_api_service.paginate(await self.get_queryset())

    @user_router.patch(path="/", response_model=schemas.ReadUserSchema)
    async def update_current_user(self, data: schemas.UpdateUserSchema):
        user = await self.update_object(
            lookup_value=self.user.id,
            data=data.model_dump(exclude_unset=True),
        )

        return user

    @user_router.delete(path="/", status_code=fastapi.status.HTTP_204_NO_CONTENT)
    async def delete_user(self):
        await self.delete_object(self.user.pk)

        return {"detail": "Success"}

    @user_router.post(path="/email/change/confirm")
    async def confirm_change_email(self, new_email: str, password: str):
        return await user_service.confirm_email_change(
            password=password,
            new_email=new_email,
            user=self.user,
        )

    @user_router.post(path="/password/reset/")
    async def reset_password(self, user_data: schemas.BaseUserPasswordSchema):
        user = await self.get_object(self.user.id)
        user.set_password(user_data.password)
        await user.asave()

        return {"detail": "Success"}
