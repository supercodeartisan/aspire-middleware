# region				-----External Imports-----
import fastapi
import typing
import celery
import typing_extensions
import jose
from django.utils import timezone
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from oauthlib.oauth2.rfc6749 import errors as oauthlib_errors
from utils.api import service as utils_service
from django.conf import settings

# endregion

# region				-----Internal Imports-----
from ..... import models
from .. import schemas

# endregion

# region			  -----Supporting Variables-----
EMAIL_TOKEN_EXPIRE = 60  # ? minutes

# endregion


async def authenticate_user(email: str, password: str) -> typing.Type[models.User]:
    user = await models.User.objects.filter(email=email).afirst()

    credentials_exception = fastapi.HTTPException(
        status_code=fastapi.status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect email or password",
    )

    if user is None or not user.check_password(password):
        raise credentials_exception

    if not user.email_verified:
        raise fastapi.HTTPException(
            status_code=fastapi.status.HTTP_401_UNAUTHORIZED,
            detail="Email not verified",
        )

    return user


async def get_google_oauth_client(redirect_uri: str):
    return InstalledAppFlow.from_client_config(
        client_config={
            "installed": {
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://accounts.google.com/o/oauth2/token",
            }
        },
        scopes=[
            "openid",
            "https://www.googleapis.com/auth/userinfo.email",
            "https://www.googleapis.com/auth/userinfo.profile",
        ],
        redirect_uri=redirect_uri,
    )


async def get_google_user_data(token: str, redirect_uri: str):
    oauth_client = await get_google_oauth_client(redirect_uri)

    try:
        oauth_client.fetch_token(code=token)
    except oauthlib_errors.InvalidGrantError:
        return None

    user_info_service = build("oauth2", "v2", credentials=oauth_client.credentials)

    return user_info_service.userinfo().get().execute()


class UserService:
    async def get_auth_tokens(
        self,
        form_data: typing_extensions.Annotated[
            fastapi.security.OAuth2PasswordRequestForm,
            fastapi.Depends(),
        ],
    ):
        user = await authenticate_user(form_data.username, form_data.password)

        data = {"subject": user.id}

        access_token = await utils_service.create_access_token(data=data)
        refresh_token = await utils_service.create_refresh_token(data=data)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

    async def refresh_token(self, token_data: schemas.RefreshTokenInputSchema):
        token_error = fastapi.HTTPException(status_code=401, detail="Invalid token")

        try:
            payload = await utils_service.decode_token(token_data.refresh_token)

            if payload.get("token_type") != "refresh" or "subject" not in payload:
                raise token_error

            new_access_token = await utils_service.create_access_token(
                data={"subject": payload.get("subject")}
            )

            return {"access_token": new_access_token, "token_type": "bearer"}

        except jose.JWTError:
            raise token_error

    async def authenticate_with_google(
        self,
        token_data: schemas.GoogleInputSchema,
    ) -> typing.Dict[typing.AnyStr, typing.AnyStr]:
        user_data = await get_google_user_data(
            token=token_data.token,
            redirect_uri=token_data.redirect_uri,
        )

        if not user_data:
            raise fastapi.HTTPException(
                status_code=fastapi.status.HTTP_403_FORBIDDEN,
                detail="Could not validate credentials",
            )

        user_email = user_data.get("email")

        user = await models.User.objects.filter(email=user_email).afirst()

        if not user:
            user = await models.User.objects.acreate(
                email=user_email,
                email_verified=True,
                registered_using_social_media=True,
            )

            await models.UserSettings.objects.acreate(user=user)

        data = {"subject": user.id}
        access_token = await utils_service.create_access_token(data=data)
        refresh_token = await utils_service.create_refresh_token(data=data)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

    async def register(
        self, data: schemas.RegistrationUserSchema
    ) -> typing.Type[models.User]:
        if await models.User.objects.filter(email=data.email).aexists():
            raise fastapi.HTTPException(
                status_code=fastapi.status.HTTP_400_BAD_REQUEST,
                detail="Email has been already taken",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user = models.User(**data.model_dump())
        user.set_password(user.password)

        await user.asave()

        token = await utils_service.create_access_token(
            data={"subject": user.id},
            expire_delta=timezone.timedelta(minutes=EMAIL_TOKEN_EXPIRE),
        )
        kwargs = {"email": user.email, "token": token}

        celery.current_app.send_task(name="send_email_confirmation", kwargs=kwargs)

        return user

    async def change_email(self, token: str):
        token_error = fastapi.HTTPException(status_code=400, detail="Invalid token")

        payload = await utils_service.decode_token(token)

        subject = payload.get("subject")
        new_email = payload.get("new_email")

        if (
            payload.get("token_type") != "access"
            or subject is None
            or new_email is None
        ):
            raise token_error

        if not await models.User.objects.filter(id=subject).aexists():
            token_error.detail = "Account with this email address doesn't exist"

            raise token_error

        user = await models.User.objects.filter(id=subject).afirst()

        user.email = new_email
        await user.asave()

        return user

    async def send_confirm_email(self, user_data: schemas.BaseUserSchema):
        user = await models.User.objects.filter(email=user_data.email).afirst()

        if user is None:
            raise fastapi.HTTPException(
                status_code=fastapi.status.HTTP_400_BAD_REQUEST,
                detail="Account with this email address doesn't exist",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token = await utils_service.create_access_token(
            data={"subject": user.id},
            expire_delta=timezone.timedelta(minutes=EMAIL_TOKEN_EXPIRE),
        )

        kwargs = {"email": user.email, "token": token}

        celery.current_app.send_task(name="send_email_confirmation", kwargs=kwargs)

        return {"detail": "Success"}

    async def confirm_email_change(
        self, user: typing.Type[models.User], new_email: str, password: str
    ):
        if await models.User.objects.filter(email=new_email).aexists():
            raise fastapi.HTTPException(
                status_code=fastapi.status.HTTP_400_BAD_REQUEST,
                detail="Email has been already taken",
                headers={"WWW-Authenticate": "Bearer"},
            )

        credentials_exception = fastapi.HTTPException(
            status_code=fastapi.status.HTTP_400_BAD_REQUEST,
            headers={"WWW-Authenticate": "Bearer"},
            detail="Incorrect password",
        )

        if not user.check_password(password):
            raise credentials_exception

        token = await utils_service.create_access_token(
            data={"subject": user.id, "new_email": new_email},
            expire_delta=timezone.timedelta(minutes=EMAIL_TOKEN_EXPIRE),
        )

        kwargs = {
            "email": user.email,
            "new_email": new_email,
            "token": token,
        }

        celery.current_app.send_task(
            name="send_email_change_confirmation",
            kwargs=kwargs,
        )

        return {"detail": "Success"}

    async def confirm_password_reset(self, user_data: schemas.BaseUserSchema):
        user = await models.User.objects.filter(email=user_data.email).afirst()

        if user is None:
            raise fastapi.HTTPException(
                status_code=fastapi.status.HTTP_400_BAD_REQUEST,
                detail="Account with this email address doesn't exist",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token = await utils_service.create_access_token(
            data={"subject": user.id},
            expire_delta=timezone.timedelta(minutes=EMAIL_TOKEN_EXPIRE),
        )

        kwargs = {"email": user.email, "token": token}

        celery.current_app.send_task(
            name="send_password_reset_confirmation",
            kwargs=kwargs,
        )

        return {"detail": "Success"}
