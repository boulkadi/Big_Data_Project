import re

from pyspark.sql import DataFrame, functions as F

import config
from common import build_session, read_messages


def keyword_score(text_col, keywords: list[str]):
    pattern = "|".join(r"(?i)\b" + re.escape(k) + r"\b" for k in keywords)
    return F.size(F.split(text_col, pattern)) - 1


def classify(df: DataFrame) -> DataFrame:
    text_col = F.lower(F.col("text"))
    for label in config.CLASSES:
        df = df.withColumn(f"_score_{label}", keyword_score(text_col, config.KEYWORDS[label]))

    score_cols = [F.col(f"_score_{label}") for label in config.CLASSES]
    df = df.withColumn("_hits", sum(score_cols))

    expr = F.lit(config.CLASSES[-1])
    for label in reversed(config.CLASSES[:-1]):
        better = F.lit(True)
        for other in config.CLASSES:
            if other == label:
                continue
            better = better & (F.col(f"_score_{label}") >= F.col(f"_score_{other}"))
        expr = F.when(better, F.lit(label)).otherwise(expr)
    expr = F.when(F.col("_hits") == 0, F.lit("Inconnu")).otherwise(expr)

    df = df.withColumn("domaine", expr)
    temp_cols = [f"_score_{label}" for label in config.CLASSES] + ["_hits"]
    return df.drop(*temp_cols)


def main() -> None:
    spark = build_session("JobOffers-Keywords")
    messages = read_messages(spark)
    result = classify(messages).select(
        F.substring("text", 1, 90).alias("text"), "domaine", "source", "sent_at"
    )

    config.CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    query = (
        result.writeStream.format("console")
        .option("truncate", "false")
        .option("checkpointLocation", str(config.CHECKPOINT_DIR / "stream_keywords"))
        .outputMode("append")
        .trigger(processingTime=config.TRIGGER_INTERVAL)
        .start()
    )
    print(
        f"Level 1 démarré : lecture de '{config.KAFKA_TOPIC}' -> classification par mots-clés (Ctrl+C pour arrêter)",
        flush=True,
    )
    query.awaitTermination()


if __name__ == "__main__":
    main()
