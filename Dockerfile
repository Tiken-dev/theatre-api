FROM astral/uv:python3.13-trixie-slim

LABEL author="creedbroth@gmail.com"

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml uv.lock ./

ENV UV_PROJECT_ENVIRONMENT=/opt/venv
ENV PATH="/opt/venv/bin:$PATH"
ENV UV_LINK_MODE=copy

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-install-project

COPY . .

RUN adduser \
    --disabled-password \
    --no-create-home \
    django-user

USER django-user
