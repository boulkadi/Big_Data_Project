import argparse
import csv
import random

import config

COMPANIES = [
    "Atlas Tech", "Nova Solutions", "Orange Digital", "OCP Group",
    "Maroc Telecom", "Capgemini", "Sopra Banking", "Inwi",
    "Attijariwafa Bank", "CGI", "Deloitte", "Amadeus", "Ubisoft",
    "BNP Paribas", "Société Générale", "DataCraft", "CloudNova",
    "SecuriTech", "DevFactory", "Startupify",
]

CITIES = [
    "Casablanca", "Rabat", "Marrakech", "Tanger", "Fès", "Agadir",
    "Paris", "Lyon", "Marseille", "Toulouse", "Nantes", "Lille",
    "Télétravail",
]

CONTRACTS = [
    "CDI, salaire selon profil.",
    "CDD 12 mois renouvelable.",
    "Freelance, mission longue durée.",
    "Stage 6 mois.",
    "Alternance 24 mois.",
]

TEMPLATES = {
    "Data": {
        "titles": [
            "Data Engineer", "Data Analyst", "Data Scientist",
            "Ingénieur Big Data", "Analyste BI", "Data Architect",
        ],
        "missions": [
            "Concevoir et maintenir des pipelines de données batch et streaming",
            "Analyser les indicateurs métier et créer des tableaux de bord Power BI",
            "Développer des modèles de machine learning pour la prédiction de la demande",
            "Mettre en place un entrepôt de données et des flux ETL avec Spark et Airflow",
            "Exploiter de grands volumes de données avec Hadoop, Hive et Spark SQL",
            "Réaliser des études statistiques et des analyses prédictives pour le marketing",
            "Industrialiser des modèles de NLP et de recommandation en production",
            "Nettoyer, transformer et modéliser les données clients dans un data warehouse",
            "Construire des datasets analytiques et automatiser les rapports avec Python",
            "Déployer les traitements de données sur une infrastructure cloud AWS avec Docker",
        ],
        "stacks": [
            "Python, Spark, SQL, Airflow",
            "Power BI, DAX, SQL Server, Excel",
            "Python, pandas, scikit-learn, MLflow",
            "Spark, Scala, Kafka, Hive, HDFS",
            "dbt, Snowflake, BigQuery, Python",
            "Talend, SSIS, Oracle, Power BI",
            "Python, Docker, AWS, Kubernetes",
        ],
    },
    "Developpement": {
        "titles": [
            "Développeur Full Stack", "Développeur Back-end",
            "Développeur Front-end", "Ingénieur Logiciel",
            "Développeur Java", "Développeur Web", "Développeur Mobile",
        ],
        "missions": [
            "Développer des applications web robustes et des API REST",
            "Participer à la conception et au développement de nouvelles fonctionnalités",
            "Écrire du code testé et maintenable selon les bonnes pratiques",
            "Intégrer des maquettes et développer des interfaces utilisateur réactives",
            "Concevoir une architecture microservices et optimiser les performances",
            "Assurer la maintenance corrective et évolutive des applications existantes",
            "Collaborer avec les équipes produit et les designers UI/UX",
            "Développer des services back-end et des bases de données relationnelles",
            "Déployer les applications avec Docker sur un serveur Linux",
            "Contribuer aux revues de code et à l'intégration continue avec GitLab",
        ],
        "stacks": [
            "Java, Spring Boot, Angular, PostgreSQL",
            "React, TypeScript, Node.js, MongoDB",
            "Python, Django, REST, MySQL",
            "PHP, Laravel, JavaScript, Vue.js",
            "C#, .NET, SQL Server, Azure DevOps",
            "Flutter, Dart, Firebase",
            "HTML, CSS, JavaScript, Git",
        ],
    },
    "Securite": {
        "titles": [
            "Analyste SOC", "Pentester", "Ingénieur Sécurité",
            "Consultant Cybersécurité", "Responsable Sécurité SI",
            "Analyste Threat Intelligence", "Architecte Sécurité",
        ],
        "missions": [
            "Surveiller les événements de sécurité et analyser les alertes du SIEM",
            "Réaliser des tests d'intrusion et des audits de vulnérabilité",
            "Définir et appliquer la politique de sécurité du système d'information",
            "Répondre aux incidents de sécurité et mener les enquêtes forensiques",
            "Sécuriser les applications et les infrastructures contre les menaces",
            "Mettre en place des solutions de protection des données et de gestion des accès",
            "Effectuer une veille sur les vulnérabilités et les menaces cyber",
            "Sensibiliser les collaborateurs aux risques de phishing et d'ingénierie sociale",
            "Analyser les attaques et documenter les scénarios selon MITRE ATT&CK",
            "Superviser les sondages de sécurité et les journaux des serveurs Linux",
        ],
        "stacks": [
            "SIEM, Splunk, EDR, CrowdStrike",
            "Nmap, Burp Suite, Metasploit, Kali Linux",
            "ISO 27001, EBIOS, gestion des risques",
            "Firewall, IDS/IPS, WAF, Fortinet",
            "IAM, Active Directory, Microsoft Defender",
            "SOC, MITRE ATT&CK, Threat Hunting",
            "Python, Bash, Linux, Docker",
        ],
    },
    "Cloud": {
        "titles": [
            "Ingénieur Cloud", "DevOps Engineer", "Site Reliability Engineer",
            "Architecte Cloud", "Ingénieur Infrastructure",
            "Platform Engineer", "Consultant Cloud",
        ],
        "missions": [
            "Déployer et administrer des infrastructures cloud sur AWS et Azure",
            "Automatiser le provisionnement des environnements avec Terraform et Ansible",
            "Gérer un cluster Kubernetes et accompagner la conteneurisation des applications",
            "Mettre en place des pipelines CI/CD et superviser la plateforme",
            "Optimiser les coûts et la disponibilité de l'infrastructure cloud",
            "Assurer l'exploitation et la haute disponibilité des services en production",
            "Administrer les serveurs Linux et les services cloud hébergés",
            "Concevoir une architecture cloud native scalable et résiliente",
            "Superviser la plateforme avec Prometheus et Grafana",
            "Déployer des microservices conteneurisés avec Docker et ArgoCD",
        ],
        "stacks": [
            "AWS, Terraform, Kubernetes, Docker",
            "Azure, AKS, Azure DevOps, Helm",
            "GCP, GKE, Jenkins, GitLab CI",
            "Linux, Ansible, Prometheus, Grafana",
            "Kubernetes, Docker, ArgoCD, Rancher",
            "AWS Lambda, S3, IAM, CloudFormation",
            "Python, Bash, Terraform, Linux, Docker",
        ],
    },
}


def make_offer(domain: str, rng: random.Random) -> str:
    tpl = TEMPLATES[domain]
    title = rng.choice(tpl["titles"])
    mission = rng.choice(tpl["missions"])
    stack = rng.choice(tpl["stacks"])
    company = rng.choice(COMPANIES)
    city = rng.choice(CITIES)
    contract = rng.choice(CONTRACTS)
    return (
        f"{title} chez {company} à {city}. {mission}. "
        f"Environnement technique : {stack}. {contract}"
    )


def generate_rows(n_per_class: int, seed: int) -> list[tuple[str, str]]:
    rng = random.Random(seed)
    rows: list[tuple[str, str]] = []
    for label in config.CLASSES:
        seen: set[str] = set()
        attempts = 0
        while len(seen) < n_per_class and attempts < n_per_class * 20:
            attempts += 1
            text = make_offer(label, rng)
            if text in seen:
                continue
            seen.add(text)
            rows.append((text, label))
    rng.shuffle(rows)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Génère train.csv et jobs.txt")
    parser.add_argument("--n-train", type=int, default=60, help="offres par classe pour l'entraînement")
    parser.add_argument("--n-stream", type=int, default=12, help="offres par classe pour jobs.txt")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    config.DATA_DIR.mkdir(parents=True, exist_ok=True)

    train_rows = generate_rows(args.n_train, args.seed)
    with open(config.TRAIN_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["text", "label"])
        writer.writerows(train_rows)

    stream_rows = generate_rows(args.n_stream, args.seed + 1)
    with open(config.JOBS_FILE, "w", encoding="utf-8") as f:
        for text, _label in stream_rows:
            f.write(text + "\n")

    print(f"{config.TRAIN_CSV} : {len(train_rows)} offres labellisées")
    print(f"{config.JOBS_FILE} : {len(stream_rows)} offres à rejouer")


if __name__ == "__main__":
    main()
