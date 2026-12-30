from datetime import datetime, timezone

from elasticsearch import Elasticsearch, helpers
from pyspark.ml import PipelineModel

import config
from common import build_session, read_messages


def ensure_index(es: Elasticsearch) -> None:
    if es.indices.exists(index=config.ES_INDEX):
        return
    mappings = {
        "properties": {
            "text": {"type": "text"},
            "domaine": {"type": "keyword"},
            "source": {"type": "keyword"},
            "sent_at": {"type": "date"},
            "processed_at": {"type": "date"},
            "batch_id": {"type": "long"},
        }
    }
    es.indices.create(index=config.ES_INDEX, mappings=mappings)
    print(f"Index Elasticsearch '{config.ES_INDEX}' créé.", flush=True)


def main() -> None:
    spark = build_session("JobOffers-Elasticsearch")
    es = Elasticsearch(config.ES_HOST)
    if not es.ping():
        raise SystemExit(
            f"Elasticsearch injoignable sur {config.ES_HOST}. Lancez 'docker compose up -d'."
        )
    ensure_index(es)

    model = PipelineModel.load(str(config.MODEL_PATH))
    messages = read_messages(spark)
    predicted = model.transform(messages).select("text", "domaine", "source", "sent_at")

    def write_batch(batch_df, batch_id: int) -> None:
        rows = batch_df.collect()
        if not rows:
            return
        processed_at = datetime.now(timezone.utc).isoformat()
        actions = [
            {
                "_index": config.ES_INDEX,
                "_source": {
                    "text": row["text"],
                    "domaine": row["domaine"],
                    "source": row["source"],
                    "sent_at": row["sent_at"],
                    "processed_at": processed_at,
                    "batch_id": batch_id,
                },
            }
            for row in rows
        ]
        helpers.bulk(es, actions)
        counts: dict[str, int] = {}
        for row in rows:
            counts[row["domaine"]] = counts.get(row["domaine"], 0) + 1
        print(f"[batch {batch_id}] {len(rows)} offres indexées -> {counts}", flush=True)

    config.CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    query = (
        predicted.writeStream.foreachBatch(write_batch)
        .option("checkpointLocation", str(config.CHECKPOINT_DIR / "stream_es"))
        .outputMode("append")
        .trigger(processingTime=config.TRIGGER_INTERVAL)
        .start()
    )
    print(
        f"Level 3 démarré : Kafka -> MLlib -> Elasticsearch (index '{config.ES_INDEX}') (Ctrl+C pour arrêter)",
        flush=True,
    )
    query.awaitTermination()


if __name__ == "__main__":
    main()
