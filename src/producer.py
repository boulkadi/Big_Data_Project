import argparse
import json
import time
from datetime import datetime, timezone

from kafka import KafkaProducer

import config


def build_producer(bootstrap: str) -> KafkaProducer:
    return KafkaProducer(
        bootstrap_servers=bootstrap,
        value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode("utf-8"),
        key_serializer=lambda k: k.encode("utf-8") if k else None,
        acks="all",
        retries=3,
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Level 1 : lit un fichier texte ligne par ligne et envoie chaque ligne dans un topic Kafka"
    )
    parser.add_argument("--file", default=str(config.JOBS_FILE))
    parser.add_argument("--topic", default=config.KAFKA_TOPIC)
    parser.add_argument("--bootstrap", default=config.KAFKA_BOOTSTRAP_SERVERS)
    parser.add_argument("--delay", type=float, default=0.5, help="pause entre deux messages (secondes)")
    parser.add_argument("--loop", action="store_true", help="rejouer le fichier en boucle")
    args = parser.parse_args()

    producer = build_producer(args.bootstrap)
    sent = 0
    try:
        while True:
            with open(args.file, encoding="utf-8") as f:
                for line in f:
                    text = line.strip()
                    if not text:
                        continue
                    message = {
                        "text": text,
                        "source": "file",
                        "sent_at": datetime.now(timezone.utc).isoformat(),
                    }
                    producer.send(args.topic, key="file", value=message)
                    producer.flush()
                    sent += 1
                    preview = text if len(text) <= 90 else text[:87] + "..."
                    print(f"[{sent:04d}] -> topic '{args.topic}' : {preview}", flush=True)
                    time.sleep(args.delay)
            if not args.loop:
                break
            print("Fin du fichier, redémarrage dans 2 secondes...", flush=True)
            time.sleep(2)
    except KeyboardInterrupt:
        print(f"\nArrêt du producer après {sent} messages.")
    finally:
        producer.close()


if __name__ == "__main__":
    main()
