FROM python:3.12.14-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /opt/loom/requirements.txt
RUN python -m pip install --no-cache-dir -r /opt/loom/requirements.txt
WORKDIR /app
COPY project/ /app/
RUN git init -q && git config core.autocrlf false && git add . && git -c user.name=Baseline -c user.email=baseline@example.invalid commit -qm baseline
