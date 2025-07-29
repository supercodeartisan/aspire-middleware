# region				-----External Imports-----
import celery
import logging
from django.core.mail import EmailMessage
from django.conf import settings

# endregion

# region				-----Internal Imports-----
from . import texts

# endregion

# region			  -----Supporting Variables-----
logger = logging.getLogger(__name__)

COMPANY = "NeuralDynamics"
# endregion


@celery.shared_task(name="send_email_confirmation")
def send_email_confirmation(email: str, token: str) -> None:
    subject = "Welcome to {company} - Confirm Your Email".format(company=COMPANY)

    confirmation_link = (
        f"https://{settings.FRONTEND_DOMAIN}/auth/confirm-email?token={token}"
    )

    body = texts.EMAIL_CONFIRMATION_TEXT.format(
        email=email,
        company=COMPANY,
        confirmation_link=confirmation_link,
    )

    email = EmailMessage(
        subject=subject,
        body=body,
        from_email=settings.EMAIL_HOST_USER,
        to=[email],
    )
    email.send()


@celery.shared_task(name="send_password_reset_confirmation")
def send_password_reset_confirmation(email: str, token: str) -> None:
    subject = "{company} - Password Reset Confirmation".format(company=COMPANY)

    confirmation_link = (
        f"https://{settings.FRONTEND_DOMAIN}/auth/password-new?token={token}"
    )

    body = texts.PASSWORD_RESET_CONFIRMATION_TEXT.format(
        email=email,
        company=COMPANY,
        confirmation_link=confirmation_link,
        expiration_time=settings.API_SETTINGS.ACCESS_TOKEN_EXPIRE,
    )

    email = EmailMessage(
        subject=subject,
        body=body,
        from_email=settings.EMAIL_HOST_USER,
        to=[email],
    )
    email.send()


@celery.shared_task(name="send_email_change_confirmation")
def send_email_change_confirmation(email: str, new_email: str, token: str) -> None:
    subject = "{company} - Email Change Confirmation".format(company=COMPANY)

    confirmation_link = (
        f"https://{settings.FRONTEND_DOMAIN}/auth/confirm-email-change?token={token}"
    )

    body = texts.EMAIL_CHANGE_CONFIRMATION_TEXT.format(
        email=email,
        company=COMPANY,
        new_email=new_email,
        confirmation_link=confirmation_link,
        expiration_time=settings.API_SETTINGS.ACCESS_TOKEN_EXPIRE,
    )

    email = EmailMessage(
        subject=subject,
        body=body,
        from_email=settings.EMAIL_HOST_USER,
        to=[email],
    )
    email.send()
