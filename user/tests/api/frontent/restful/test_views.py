# region				-----External Imports-----
import fastapi
import logging
import pytest
import typing

from fastapi import testclient
from user import models as user_models
from website import asgi

# endregion


# region			  -----Supporting Variables-----
DEFAULT_API_ROUTE = f"/api/frontend/user"

logger = logging.getLogger(__name__)
client = testclient.TestClient(asgi.app)
# endregion


@pytest.mark.django_db(transaction=True)
class TestTokenEndpoint:
    @pytest.fixture
    def url(self) -> str:
        return f"{DEFAULT_API_ROUTE}/token"

    @pytest.fixture
    def user(self, user_factory):
        return user_factory.create()

    def test_token_if_such_user_does_not_exists(self, url: str):
        data = {"username": "johna", "password": "password"}
        response = client.post(url=url, data=data)
        assert response.status_code == fastapi.status.HTTP_401_UNAUTHORIZED
        assert response.json() == {"detail": "Incorrect email or password"}

    def test_token_if_user_exists_and_not_verified(self, url: str, user):
        assert user_models.User.objects.count() == 1

        data = {"username": user.email, "password": "Password123!"}

        response = client.post(url=url, data=data)
        assert response.status_code == fastapi.status.HTTP_401_UNAUTHORIZED

        response_data = response.json()

        assert response_data == {"detail": "Email not verified"}

    def test_token_if_user_exists_and_verified(self, url: str, user_factory):
        user = user_factory.create(email_verified=True)

        assert user_models.User.objects.count() == 1

        data = {"username": user.email, "password": "Password123!"}

        response = client.post(url=url, data=data)
        assert response.status_code == fastapi.status.HTTP_200_OK

        response_data = response.json()

        assert "access_token" in response_data
        assert "refresh_token" in response_data
        assert response_data.get("token_type") == "bearer"

    def test_token_if_incorect_username(self, url: str, user):
        assert user_models.User.objects.count() == 1

        username = "incorect_username"
        password = "Password123!"

        assert user.username != username
        assert user.check_password(password)

        data = {"username": username, "password": password}
        response = client.post(url=url, data=data)
        assert response.status_code == fastapi.status.HTTP_401_UNAUTHORIZED
        assert response.json() == {"detail": "Incorrect email or password"}

    def test_token_if_incorect_password(self, url: str, user):
        assert user_models.User.objects.count() == 1

        password = "incorrectPassword123!"

        assert not user.check_password(password)

        data = {"username": user.username, "password": password}
        response = client.post(url=url, data=data)
        assert response.status_code == fastapi.status.HTTP_401_UNAUTHORIZED
        assert response.json() == {"detail": "Incorrect email or password"}
