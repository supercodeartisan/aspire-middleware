FROM python:3.10-slim

WORKDIR /usr/src/app/

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

RUN apt-get update && apt-get install -y bash curl && curl -1sLf \
    'https://dl.cloudsmith.io/public/infisical/infisical-cli/setup.deb.sh' | bash \
    && apt-get update && apt-get install -y infisical

RUN pip install --upgrade pip wheel

COPY ./requirements.txt .

RUN apt-get update && apt-get install -y libwebp-dev g++ gcc gettext git
RUN apt install gettext -y
RUN pip install -r requirements.txt --no-cache-dir

COPY ./entrypoint.sh .

COPY . .

ENTRYPOINT ["/usr/src/app/entrypoint.sh"]