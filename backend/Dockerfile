FROM python:3.12-slim

WORKDIR /app

# git is required for cloning; cleaned apt lists keep the image smaller.
RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

RUN mkdir -p /data

ENV PYTHONPATH=/app
ENV DATABASE_URL=sqlite:////data/securedeploy.db

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
