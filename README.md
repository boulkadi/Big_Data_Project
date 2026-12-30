# Classification automatique d'offres d'emploi en temps réel

Deux producteurs publient des annonces dans le topic Kafka `job-offers`. Le premier lit en boucle un fichier de 48 offres fictives en français. Le second interroge Mastodon toutes les dix secondes et retient les publications qui contiennent l'un des termes définis dans [docker-compose.yml](docker-compose.yml).

Spark Structured Streaming lit les mêmes messages pour comparer deux méthodes de classement, l'une par mots-clés et l'autre par régression logistique. Le tableau de bord Kibana affiche les prédictions du modèle MLlib.

## Lancer le projet en local

Démarrez Docker Desktop avec Docker Compose v2, puis ouvrez un terminal à la racine du dépôt. L'[image du projet](Dockerfile) contient Python 3.11 et Java 17. Sa construction nécessite une connexion Internet pour télécharger les dépendances Python et le connecteur Kafka de Spark.

```sh
docker compose up -d --build
docker compose ps -a
```

Les services `kafka-init`, `data-generator`, `train-model` et `kibana-init` s'arrêtent une fois leur travail terminé. La mention `Exited (0)` indique qu'ils ont réussi. Les deux traitements qui utilisent le modèle attendent la fin de l'entraînement avant de démarrer.

Cette configuration est prévue pour une machine locale. L'authentification d'Elasticsearch est désactivée.

## Suivre une annonce

1. Dans [Kafka UI](http://localhost:8080), ouvrez *Topics → job-offers → Messages*. Dépliez une ligne pour lire le texte de l'annonce, sa source (`file` ou `mastodon`) et son horodatage `sent_at`.
2. Consultez le [compteur de documents dans Elasticsearch](http://localhost:9200/job-offers/_count?pretty). Actualisez la page après quelques secondes pour voir si Spark a indexé de nouveaux lots.
3. Ouvrez le [tableau de bord Kibana](http://localhost:5601/app/dashboards#/view/job-offers-dashboard). Dans *Discover*, sélectionnez la vue `job-offers` et recherchez quelques mots de l'intitulé dans le champ `text`. Le champ `domaine` donne la prédiction du modèle.

Pour isoler les publications de Mastodon, saisissez `source: "mastodon"` dans la barre de recherche de Kibana. La période affichée porte sur `processed_at`, l'heure à laquelle Spark a traité le lot. Pour une publication Mastodon, `sent_at` correspond à sa date de publication. Pour une offre du fichier, il correspond à l'heure de son envoi à Kafka.

Si le filtre ne renvoie aucun résultat, consultez le journal du producteur. Il indique les envois à Kafka, les périodes d'attente et les erreurs d'accès à l'API. Le fichier continue d'alimenter Kafka même si aucune nouvelle publication ne passe le filtre.

```sh
docker compose logs --tail 30 producer-mastodon
```

![Répartition des messages par domaine et par source dans Kibana](rapport/captures/10b_kibana_dashboard_bottom.png)

Sur cette capture, les 3 463 documents correspondent à 72 lectures des 48 offres du fichier et à 7 publications Mastodon. Chaque passage dans Kafka donne lieu à un nouveau document. Le compteur mesure donc le nombre de messages traités, répétitions comprises.

## Comparer les classements

Trois traitements Spark lisent le topic indépendamment. Pour comparer leurs résultats, repérez une même annonce par son texte et son champ `sent_at` dans les deux premiers journaux.

```sh
docker compose logs --tail 50 stream-keywords
docker compose logs --tail 50 stream-ml
docker compose logs --tail 10 stream-to-es
```

[`stream-keywords`](src/stream_keywords.py) compte les occurrences des termes de chaque domaine. En cas d'égalité, le premier domaine dans [la liste des classes](src/config.py) l'emporte. Si aucun terme ne correspond, le résultat est `Inconnu`.

[`stream-ml`](src/stream_ml.py) affiche la prédiction du modèle entraîné sur des textes français. Le modèle utilise une représentation TF-IDF et attribue à chaque annonce l'une des quatre classes `Data`, `Developpement`, `Securite` ou `Cloud`. [`stream-to-es`](src/stream_to_es.py) applique ce même modèle et écrit les résultats par lots dans l'index Elasticsearch `job-offers`.

Lors de notre essai, le modèle a correctement classé les 35 annonces du jeu de test. Le [générateur](src/generate_data.py) les avait produites à partir des mêmes gabarits que les 205 annonces d'entraînement.

Sur Mastodon, le modèle a classé une offre de *Backend Software Engineer* dans le domaine `Cloud`. La méthode par mots-clés a renvoyé `Inconnu` car le dictionnaire contient `back-end` avec un trait d'union et aucun autre terme de l'annonce ne correspondait.

Le [rapport](rapport/rapport.tex) détaille les résultats des deux méthodes sur six publications en anglais. Les [captures de l'essai](rapport/captures/) montrent les messages aux différentes étapes du traitement.

## Arrêter les services

```sh
docker compose down
```

Les volumes Docker conservent les données de Kafka et d'Elasticsearch, les fichiers générés, le modèle et les points de reprise de Spark entre deux lancements.
