FROM python:3.12-slim
ARG UID
ARG GID
ARG USERNAME=user
ARG GROUPNAME=user
ARG TZ=Asia/Tokyo
ENV APP_ROOT_PATH=/opt/app

LABEL maintainer="tnakagami"
LABEL description="Build the environment of Django application"

COPY ./pyproject.toml /opt/pyproject.toml

RUN    set -eux \
    && BUILD_DEPS="build-essential pkg-config libffi-dev libssl-dev python3-dev libpq-dev libldap-dev libsasl2-dev curl" \
    && apt-get update \
    && apt-get upgrade \
    && apt-get install -y --no-install-recommends \
       bash \
       ca-certificates \
       tzdata \
       libpq5 \
       gettext \
       libsasl2-2 \
       libldap-common \
       ${BUILD_DEPS} \
    && ln -snf /usr/share/zoneinfo/${TZ} /etc/localtime \
    && echo ${TZ} > /etc/timezone \
    && pip install --no-cache-dir --upgrade pip setuptools \
    && pip install poetry \
    \
    # Create user
    \
    && groupadd -g ${GID} ${GROUPNAME} \
    && useradd \
         --no-log-init \
         --shell /bin/bash \
         --create-home --home-dir /opt/home \
         --gid ${GID} --uid ${UID} \
         ${USERNAME} \
    && mkdir -p ${APP_ROOT_PATH} \
    && chown -R ${USERNAME}:${GROUPNAME} /opt/home

RUN   cd /opt \
    \
    # Install mandatory libraries
    \
    && poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi --only main \
    && cd / \
    \
    # Delete temporary libraries
    \
    && apt-get purge -y --auto-remove -o APT::AutoRemove::RecommendsImportant=false ${BUILD_DEPS} \
    && rm -rf /var/lib/apt/lists/* /root/.cache /tmp/* \
    && chown -R ${USERNAME}:${GROUPNAME} /opt/pyproject.toml /opt/poetry.lock

WORKDIR ${APP_ROOT_PATH}
USER ${USERNAME}

EXPOSE 3001

CMD ["uwsgi", "--ini", "/opt/uwsgi.ini"]
