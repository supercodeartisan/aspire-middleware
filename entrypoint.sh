#!/bin/sh

export INFISICAL_TOKEN=$(infisical login --method=universal-auth --domain $INFISICAL_API_URL --client-id=$INFISICAL_MACHINE_CLIENT_ID --client-secret=$INFISICAL_MACHINE_CLIENT_SECRET --plain --silent)

if [ "$DATABASE" = "postgres" ]
then
    echo "Waiting for postgres..."

    while ! nc -z $SQL_HOST $SQL_PORT; do
      sleep 0.1
    done

    echo "PostgreSQL started"
fi

infisical export --token $INFISICAL_TOKEN --projectId $INFISICAL_PROJECT_ID --env $INFISICAL_SECRET_ENV --domain $INFISICAL_API_URL --path="/middleware/" --format=dotenv > ./.env.dev

set -a
. ./.env.dev
set +a

[ -d ./allstaticfiles/static ] || mkdir -p ./allstaticfiles/static
[ -d ./media ] || mkdir ./media

python manage.py makemigrations --noinput --merge
python manage.py migrate
python manage.py collectstatic --no-input
python manage.py createsuperuser --no-input

exec "$@"