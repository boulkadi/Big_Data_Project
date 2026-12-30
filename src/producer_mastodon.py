import argparse
import html
import json
import re
import time
from datetime import datetime, timezone

import requests
from kafka import KafkaProducer

import config

TAG_RE = re.compile(r"<[^>]+>")


def clean_html(text: str) -> str:
    text = TAG_RE.sub(" ", text or "")
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Level 4 : envoie des publications Mastodon sur l'emploi dans Kafka"
    )
    parser.add_argument("--instance", default="https://mastodon.social")
    parser.add_argument("--topic", default=config.KAFKA_TOPIC)
    parser.add_argument("--bootstrap", default=config.KAFKA_BOOTSTRAP_SERVERS)
    parser.add_argument("--delay", type=float, default=10.0, help="pause entre deux appels à l'API")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument(
        "--filter",
        default="",
        help="mots-clés séparés par des virgules pour ne garder que les posts pertinents",
    )
    args = parser.parse_args()

    keywords = [k.strip().lower() for k in args.filter.split(",") if k.strip()]
    producer = KafkaProducer(
        bootstrap_servers=args.bootstrap,
        value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode("utf-8"),
        key_serializer=lambda k: k.encode("utf-8") if k else None,
    )
    # La timeline générale de mastodon.social exige une authentification.
    url = f"{args.instance.rstrip('/')}/api/v1/timelines/tag/emploi"
    params = {"limit": args.limit, "any[]": ["recrutement", "hiring", "techjobs"]}
    last_id = 0
    sent = 0

    try:
        while True:
            try:
                response = requests.get(
                    url,
                    params=params,
                    timeout=15,
                    headers={"User-Agent": "job-offers-stream/1.0"},
                )
                response.raise_for_status()
                posts = response.json()
            except (requests.RequestException, ValueError) as exc:
                print(
                    f"Erreur réseau : {exc} ; nouvelle tentative dans {args.delay}s",
                    flush=True,
                )
                time.sleep(args.delay)
                continue

            # Mastodon renvoie les publications de la plus récente à la plus ancienne.
            for post in reversed(posts):
                post_id = int(post["id"])
                if post_id <= last_id:
                    continue
                last_id = post_id
                text = clean_html(post.get("content", ""))
                if len(text) < 20:
                    continue
                if keywords and not any(k in text.lower() for k in keywords):
                    continue
                message = {
                    "text": text[:500],
                    "source": "mastodon",
                    "sent_at": post.get("created_at")
                    or datetime.now(timezone.utc).isoformat(),
                }
                producer.send(args.topic, key="mastodon", value=message).get(timeout=30)
                sent += 1
                print(f"[{sent:04d}] -> topic '{args.topic}' : {text[:90]}", flush=True)
            if last_id:
                params["min_id"] = str(last_id)
            print(f"En attente de nouveaux posts ({args.delay}s)...", flush=True)
            time.sleep(args.delay)
    except KeyboardInterrupt:
        print(f"\nArrêt du producer après {sent} posts.")
    finally:
        producer.close()


if __name__ == "__main__":
    main()
