"""
UPL Mining Data Platform - LAB-01
Test de disponibilite des buckets MinIO (upl-bronze, upl-silver, upl-gold).

Les parametres de connexion sont lus dans le fichier .env a la racine du projet
(voir .env.example). Aucun secret n'est ecrit dans ce script.

Execution (depuis la racine du projet, environnement .venv_lab actif) :
    python Scripts/test_minio.py
"""
import os
import sys
from pathlib import Path

import boto3
from botocore.client import Config
from botocore.exceptions import BotoCoreError, ClientError
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

ENDPOINT = os.getenv("MINIO_ENDPOINT", "http://localhost:9000")
REQUIRED_BUCKETS = [
    b.strip()
    for b in os.getenv("MINIO_REQUIRED_BUCKETS", "upl-bronze,upl-silver,upl-gold").split(",")
    if b.strip()
]
LAYERS = {
    "upl-bronze": "Raw / Landing",
    "upl-silver": "Cleaned / Standardized",
    "upl-gold": "Curated / Analytics-ready",
}


def main() -> int:
    print("\n========== TEST MINIO ==========")
    print(f"Endpoint : {ENDPOINT}")

    try:
        s3 = boto3.client(
            "s3",
            endpoint_url=ENDPOINT,
            aws_access_key_id=os.getenv("MINIO_ACCESS_KEY"),
            aws_secret_access_key=os.getenv("MINIO_SECRET_KEY"),
            config=Config(signature_version="s3v4"),
            region_name="us-east-1",
        )
        existing = [b["Name"] for b in s3.list_buckets()["Buckets"]]
    except (BotoCoreError, ClientError) as exc:
        print(f"[ECHEC] Connexion a MinIO impossible : {exc}")
        return 1

    print(f"Buckets trouves : {existing}\n")

    missing = 0
    for bucket in REQUIRED_BUCKETS:
        try:
            s3.head_bucket(Bucket=bucket)
            print(f"[OK]       {bucket:<11} disponible  ({LAYERS.get(bucket, '')})")
        except ClientError as exc:
            missing += 1
            code = exc.response.get("Error", {}).get("Code", "inconnu")
            print(f"[MANQUANT] {bucket:<11} indisponible (code {code})")

    if missing:
        print(f"\nResultat : {missing} bucket(s) requis manquant(s).")
        return 1

    print(f"\nResultat : les {len(REQUIRED_BUCKETS)} buckets requis sont disponibles.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
