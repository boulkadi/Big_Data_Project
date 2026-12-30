import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
TRAIN_CSV = DATA_DIR / "train.csv"
JOBS_FILE = DATA_DIR / "jobs.txt"
MODEL_DIR = DATA_DIR / "models"
MODEL_PATH = MODEL_DIR / "job_classifier"
CHECKPOINT_DIR = PROJECT_ROOT / "checkpoints"

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "job-offers")
KAFKA_STARTING_OFFSETS = os.getenv("KAFKA_STARTING_OFFSETS", "earliest")

ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")
ES_INDEX = os.getenv("ES_INDEX", "job-offers")

SPARK_KAFKA_PACKAGE = "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1"
SPARK_MASTER = os.getenv("SPARK_MASTER", "local[*]")
SPARK_DRIVER_MEMORY = os.getenv("SPARK_DRIVER_MEMORY", "1g")
TRIGGER_INTERVAL = os.getenv("TRIGGER_INTERVAL", "3 seconds")

CLASSES = ["Data", "Developpement", "Securite", "Cloud"]

KEYWORDS = {
    "Data": [
        "data", "données", "donnees", "dataset", "spark", "hadoop", "hive",
        "sql", "power bi", "tableau de bord", "tableaux de bord",
        "machine learning", "big data", "pipeline", "pipelines", "etl",
        "analyste", "analytics", "pandas", "data warehouse",
        "entrepôt de données", "snowflake", "airflow", "mlflow",
        "statistiques", "prédictif", "prédiction", "bi", "scikit-learn",
    ],
    "Developpement": [
        "développeur", "developpeur", "développement", "developpement",
        "application", "applications", "api", "logiciel", "front-end",
        "back-end", "full stack", "java", "javascript", "react", "angular",
        "vue.js", "php", "laravel", "django", "spring", "node.js",
        "typescript", "flutter", "mobile", "microservices", "code", "web",
        "html", "css", "git", "ux", "fonctionnalités", "maquettes",
    ],
    "Securite": [
        "sécurité", "securite", "cybersécurité", "cyber", "pentest",
        "soc", "siem", "vulnérabilité", "vulnerabilite", "vulnérabilités",
        "menace", "menaces", "intrusion", "phishing", "firewall", "ids",
        "ips", "waf", "iam", "splunk", "edr", "forensique", "iso 27001",
        "ebios", "threat", "attaque", "piratage", "audit", "tests d'intrusion",
        "mitre", "sécuriser", "securiser", "accès",
    ],
    "Cloud": [
        "cloud", "aws", "azure", "gcp", "kubernetes", "docker", "terraform",
        "ansible", "devops", "jenkins", "gitlab", "helm", "prometheus",
        "grafana", "infrastructure", "conteneur", "conteneurisation",
        "conteneuriser", "s3", "lambda", "cloudformation", "sre", "aks",
        "gke", "argocd", "rancher", "linux", "intégration continue",
        "déploiement continu", "cluster", "haute disponibilité",
        "cloud native", "gitops", "vmware", "openstack", "serveurs",
    ],
}
