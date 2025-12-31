FROM python:3.13-slim

WORKDIR /code

RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY config/requirements.txt /code/config/requirements.txt
RUN pip install --no-cache-dir -r /code/config/requirements.txt

COPY app /code/app
COPY config /code/config

VOLUME /code/logs

EXPOSE 8000

ENV PYTHONPATH=/code

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]