# How To

## Start App
To create an application with fastapi template use command below
```
python manage.py startapp --template=fastapi_app <app_name>
```

## Use view mixin
1. Define a model
2. Import view mixin
3. Import fastapi_restful cbv

```py
# Example
import fastapi
from django.db import models
from fastapi_restful.cbv import cbv
from utils.api import views as utils_api_views

class CustomModel(models.Model):
    custom_field = models.CharField(
        verbose_name=_("Custom Field"),
        max_length=150,
    )

router = fastapi.APIRouter()

@cbv(router)
class CustomView(utils_api_views.APIViewMixin):
    # ? you need to set queryset for you model
    # ? don't add typing or it will be considered as query parameter
    queryset = CustomModel.objects

    # ? also you can change value for lookup_field/
    # ? by default the value is "pk" 
    # ? don't add typing or it will be considered as query parameter
    lookup_field = "pk"

    # ? you can add some dependecies to apply on each endpoint 
    user: typing.Type[models.User] = fastapi.Depends(utils_api_service.get_current_user)
    
    # ? to get object details use get_object method
    # ? predifine schemas
    @router.get(path="/{object_id}", response_model=schemas.ReadCustomObjectSchema)
    async def get_custom_object(self, object_id: int):
        return await self.get_object(object_id)
    
    # ? to create object use create_object method
    @router.post(path="/", response_model=schemas.ReadCustomObjectSchema)
    async def create_custom_object(self, data: schemas.CreateCustomObjectSchema):
        return await self.create_object(**data.model_dump(exclude_unset=True))
    
    # ? to update object use update_object method
    # ? you can user either path method or put. It don't depends on it 
    @router.patch(path="/{object_id}", response_model=schemas.ReadCustomObjectSchema)
    async def update_custom_object(self, object_id: int, data: schemas.UpdateCustomObjectSchema):
        return await self.update_object(
            lookup_value=object_id,
            data=data.model_dump(exclude_unset=True),
        )
    
    # ? to delete object use delete_object method
    @user_router.delete(path="/{object_id}")
    async def delete_custom_object(self, object_id: int):
        await self.delete_object(object_id)

        return {"detail": "Success"}


```

## Use pagination with django orm in async context
1. Define a model
2. Define a schema for list of objects
3. Define an endpoint
4. Import paginate method from utils app 
```py
# Example
import fastapi
import fastapi_pagination
import pydantic
from django.db import models
from utils.api import service as utils_api_service

class CustomModel(models.Model):
    custom_field = models.CharField(
        verbose_name=_("Custom Field"),
        max_length=150,
    )
    

class ReadCustomObjectSchema(pydantic.BaseModel):
    id: int
    custom_field: str


app = fastapi.FastAPI()

@app.get(path="/list", response_model=fastapi_pagination.Page[ReadCustomObjectSchema])
async def get_list_custom_objects():
    # ? apply any filters if you need
    queryset = CustomModel.objects.all()
    return await utils_api_service.paginate(queryset)

```

## Test
We are using [pytest-django](https://pypi.org/project/pytest-django/4.8.0/)
and [pytest-factoryboy](https://pypi.org/project/pytest-factoryboy/2.7.0/)\
To declare factories or fixtures go to the base [tests](../tests/) folder

> [!IMPORTANT]
> Do not forget to import you factories and fixtures in [conftest](../conftest.py) file

In user [tests](../user/tests/) folder you can take a look an example of writing tests

To run tests open shell of the container
```sh
docker compose exec back bash
```
Then use command below
```sh
pytest
```
You can always add arguments to command above or edit [pytest.ini](../pytest.ini) config

## To change styles in admin panel
We are using [djang-unfold](https://pypi.org/project/django-unfold/0.34.0/) for django admin panel\
To change styles in admin panel go to [unfold.py](../website/settings/third_party/unfold.py) file\
You can find list of all possible settings [here](https://github.com/unfoldadmin/django-unfold?tab=readme-ov-file#available-settingspy-options)