FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt constraints.txt ./
RUN apt-get update \
    && apt-get install -y --no-install-recommends --only-upgrade perl-base \
    && dpkg --compare-versions "$(dpkg-query -W -f='${Version}' perl-base)" ge '5.40.1-6+deb13u1' \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r requirements.txt -c constraints.txt \
    && pip check \
    && python -m pip uninstall -y pip \
    && useradd --system --uid 10001 phs
COPY app app
COPY migrations migrations
COPY alembic.ini .
USER 10001
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
