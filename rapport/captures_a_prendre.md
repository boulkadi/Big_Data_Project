# Captures d'écran à prendre

Déposer les images dans `rapport/captures/` avec exactement ces noms, puis compiler
`rapport/rapport.tex` (les emplacements vides sont remplacés automatiquement).

| N° | Fichier | Contenu attendu |
|----|---------|-----------------|
| 1 | `01_docker_compose_ps.png` | Sortie de `docker compose ps` : Kafka, Kafka UI, Elasticsearch et Kibana actifs/healthy |
| 2 | `02_generate_data.png` | Terminal de `generate_data.py` + contenu de `data/` (`train.csv`, `jobs.txt`) |
| 3 | `03_train_model.png` | Sortie de `train_model.py` : nombre d'offres, accuracy, F1, matrice de confusion |
| 4 | `04_kafka_ui_topic.png` | Kafka UI (`http://localhost:8080`) : topic `job-offers` avec les messages JSON |
| 5 | `05_stream_keywords.png` | Console de `stream_keywords.py` (niveau 1) avec les domaines classés |
| 6 | `06_stream_ml.png` | Console de `stream_ml.py` (niveau 2) avec les domaines prédits |
| 7 | `07_stream_to_es.png` | Logs de `stream_to_es.py` : `[batch N] X offres indexées -> {...}` |
| 8 | `08_elasticsearch_count.png` | `curl http://localhost:9200/job-offers/_count` et/ou `_search` |
| 9 | `09_kibana_discover.png` | Kibana > Discover sur la data view `job-offers` |
| 10 | `10_kibana_dashboard.png` | Dashboard Kibana : offre par domaine, par source, histogramme temporel |
| 11 | `11_mastodon_producer.png` | Console de `producer_mastodon.py` envoyant des posts dans Kafka |

## Ordre de prise conseillé

1. Lancer `docker compose up -d`, attendre, puis capture 1.
2. Lancer `generate_data.py` puis capture 2.
3. Lancer `train_model.py` puis capture 3.
4. Lancer `producer.py --loop` et `stream_keywords.py` puis capture 5.
5. Ouvrir Kafka UI puis capture 4.
6. Lancer `stream_ml.py` puis capture 6.
7. Lancer `stream_to_es.py`, faire la requête `_count` puis captures 7 et 8.
8. Créer la data view et le dashboard Kibana puis captures 9 et 10.
9. Lancer `producer_mastodon.py` puis capture 11 (optionnel : nouvelle capture du dashboard).

## Compilation du rapport

Sans LaTeX installé localement, importer le dossier `rapport/` dans Overleaf
(fichier principal `rapport.tex`). Avec une distribution TeX :

```bash
cd rapport
pdflatex rapport.tex
pdflatex rapport.tex
```
