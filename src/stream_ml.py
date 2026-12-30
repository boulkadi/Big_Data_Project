from pyspark.ml import PipelineModel
from pyspark.sql import functions as F

import config
from common import build_session, read_messages


def main() -> None:
    spark = build_session("JobOffers-ML")
    model = PipelineModel.load(str(config.MODEL_PATH))

    messages = read_messages(spark)
    predicted = model.transform(messages).select(
        F.substring("text", 1, 90).alias("text"), "domaine", "source", "sent_at"
    )

    config.CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    query = (
        predicted.writeStream.format("console")
        .option("truncate", "false")
        .option("checkpointLocation", str(config.CHECKPOINT_DIR / "stream_ml"))
        .outputMode("append")
        .trigger(processingTime=config.TRIGGER_INTERVAL)
        .start()
    )
    print(
        f"Level 2 démarré : lecture de '{config.KAFKA_TOPIC}' -> modèle MLlib chargé depuis {config.MODEL_PATH} (Ctrl+C pour arrêter)",
        flush=True,
    )
    query.awaitTermination()


if __name__ == "__main__":
    main()
