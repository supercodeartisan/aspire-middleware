# region				-----External Imports-----
import factory
from pytest_factoryboy import register
from user import models as user_models

# endregion


@register
class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = user_models.User

    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    email = factory.Faker("email")
    username = factory.Faker("user_name")
    password = factory.django.Password("Password123!")
