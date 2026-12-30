from pyspark.sql import DataFrame, SparkSession, functions as F, types as T

import config

MESSAGE_SCHEMA = T.StructType(
    [
        T.StructField("text", T.StringType(), True),
        T.StructField("source", T.StringType(), True),
        T.StructField("sent_at", T.StringType(), True),
    ]
)


def build_session(app_name: str) -> SparkSession:
    spark = (
        SparkSession.builder.appName(app_name)
        .master(config.SPARK_MASTER)
        .config("spark.driver.memory", config.SPARK_DRIVER_MEMORY)
        .config("spark.jars.packages", config.SPARK_KAFKA_PACKAGE)
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.ui.showConsoleProgress", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    return spark


def read_messages(spark: SparkSession) -> DataFrame:
    raw = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", config.KAFKA_BOOTSTRAP_SERVERS)
        .option("subscribe", config.KAFKA_TOPIC)
        .option("startingOffsets", config.KAFKA_STARTING_OFFSETS)
        .option("failOnDataLoss", "false")
        .load()
    )
    parsed = (
        raw.select(
            F.from_json(F.col("value").cast("string"), MESSAGE_SCHEMA).alias("m")
        )
        .select("m.*")
    )
    return parsed.filter(F.col("text").isNotNull())
