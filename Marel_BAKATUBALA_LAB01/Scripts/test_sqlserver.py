"""
UPL Mining Data Platform - LAB-01
Test de connexion Python -> SQL Server (base UPL_DWH, login upl_etl) avec pyodbc.

Les parametres de connexion sont lus dans le fichier .env a la racine du projet
(voir .env.example). Le mot de passe n'est jamais affiche.

Execution (depuis la racine du projet, environnement .venv_lab actif) :
    python Scripts/test_sqlserver.py
"""
import os
import sys
from pathlib import Path

import pyodbc
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

HOST = os.getenv("SQL_SERVER_HOST")
PORT = os.getenv("SQL_SERVER_PORT", "1433")
DATABASE = os.getenv("SQL_SERVER_DATABASE", "UPL_DWH")
USERNAME = os.getenv("SQL_SERVER_USERNAME", "upl_etl")
PASSWORD = os.getenv("SQL_SERVER_PASSWORD")
ENCRYPT = os.getenv("SQL_SERVER_ENCRYPT", "yes")
# Laboratoire : le certificat de SQL Server Express est auto-signe.
# En production : installer le certificat de l'autorite interne et garder "no".
TRUST_CERT = os.getenv("SQL_SERVER_TRUST_CERT", "no")

CONNECTION_STRING = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    f"SERVER={HOST},{PORT};"
    f"DATABASE={DATABASE};"
    f"UID={USERNAME};"
    f"PWD={PASSWORD};"
    f"Encrypt={ENCRYPT};"
    f"TrustServerCertificate={TRUST_CERT};"
    "Connection Timeout=30;"
)

QUERY = """
SELECT
    @@SERVERNAME                       AS instance,
    DB_NAME()                          AS base_courante,
    SUSER_SNAME()                      AS login_connecte,
    IS_ROLEMEMBER('db_datareader')     AS db_datareader,
    IS_ROLEMEMBER('db_datawriter')     AS db_datawriter,
    IS_ROLEMEMBER('db_ddladmin')       AS db_ddladmin,
    @@VERSION                          AS version
"""


def main() -> int:
    print("\n========== TEST PYTHON -> SQL SERVER ==========")
    print(f"Serveur  : {HOST},{PORT}")
    print(f"Base     : {DATABASE}")
    print(f"Login    : {USERNAME}")
    print(f"Pilote   : ODBC Driver 18 for SQL Server (Encrypt={ENCRYPT})\n")

    if not HOST or not PASSWORD:
        print("[ECHEC] Parametres manquants dans .env (SQL_SERVER_HOST ou SQL_SERVER_PASSWORD).")
        return 1

    try:
        with pyodbc.connect(CONNECTION_STRING) as conn:
            row = conn.cursor().execute(QUERY).fetchone()
    except pyodbc.Error as exc:
        print("[ECHEC] Connexion a SQL Server impossible.")
        print(f"Message d'erreur exact : {exc}")
        return 1

    print("[SUCCES] Connexion etablie.")
    print(f"Instance          : {row.instance}")
    print(f"Base courante     : {row.base_courante}")
    print(f"Login connecte    : {row.login_connecte}")
    print(f"Roles (1 = oui)   : db_datareader={row.db_datareader}, "
          f"db_datawriter={row.db_datawriter}, db_ddladmin={row.db_ddladmin}")
    print(f"Version           : {row.version.splitlines()[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
