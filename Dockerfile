FROM python:3.11-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYSPARK_PYTHON=python3 \
    PYSPARK_DRIVER_PYTHON=python3

RUN apt-get update \
    && apt-get install -y --no-install-recommends openjdk-17-jre-headless procps ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN pip install --no-cache-dir \
    elasticsearch==8.13.0 \
    feedparser \
    "kafka-python>=2.0.2" \
    "numpy>=1.26,<2" \
    pyspark==3.5.1 \
    requests

RUN python -c "from pyspark.sql import SparkSession; s = SparkSession.builder.master('local[1]').appName('prefetch-kafka-connector').config('spark.ui.enabled', 'false').config('spark.jars.packages', 'org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1').getOrCreate(); s.stop()"

COPY src ./src
