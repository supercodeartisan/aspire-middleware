# general-backend-structure
Example of general backend structure

## To create a superuser without any input

- ### Add fields data in your environment

#### **DJANGO_SUPERUSER_<uppercase_field_name>**

#### `.env` example

```dosini
DJANGO_SUPERUSER_USERNAME=admin
DJANGO_SUPERUSER_EMAIL=admin@mail.com
DJANGO_SUPERUSER_PASSWORD=password
```

- ### Use command below

```shell
python manage.py createsuperuser --no-input
```

## To generate data for each declared model

- ### Use command below

```shell
python manage.py generate_data [-n|--number]
```

> [!IMPORTANT]
> Useful information that developers should know. [How To](docs/HowTo.md)