# UPL Mining Data Platform – LAB-01 : Infrastructure Setup

Mise en place et validation des composants de base de la plateforme de données
UPL Mining : Ubuntu Server, Python et Kedro, Data Lake MinIO, réseau Ubuntu ↔ Windows,
SQL Server (base `UPL_DWH`) et connexion Python → SQL Server.

Le rapport complet est dans `Rapport_LAB01.pdf` et les preuves dans `Screenshots/`.

## Architecture

| Machine | Adresse | Composants |
| --- | --- | --- |
| VM Ubuntu Server 24.04.5 LTS (VirtualBox) | 192.168.56.101 | Python 3.11 (`.venv_lab`), Kedro 1.9, MinIO (Docker), pilote ODBC 18 |
| Hôte Windows | 192.168.56.1 | SQL Server 2025 Express (`SQLEXPRESS`, TCP 1433), base `UPL_DWH`, VS Code |

Réseau : carte NAT (accès Internet de la VM) et réseau privé hôte VirtualBox
`192.168.56.0/24` (communication VM ↔ Windows).

## Contenu du dépôt

```
.
├── Rapport_LAB01.pdf          Rapport technique
├── Screenshots/               Captures 01 à 14 (légendées dans le rapport)
├── Scripts/
│   ├── test_minio.py          Test de disponibilité des buckets MinIO
│   └── test_sqlserver.py      Test de connexion pyodbc vers UPL_DWH
├── sql/
│   ├── 01_create_upl_dwh_upl_etl.sql   Création de UPL_DWH et du login upl_etl
│   └── 02_verification.sql             Requêtes de vérification
├── requirements.txt           Dépendances Python
├── .env.example               Modèle de configuration (sans secret)
├── docker-compose.yml         Service MinIO
└── README.md
```

## Prérequis

**Sur la VM Ubuntu Server 24.04**

- Python 3.11 (`python3.11`, `python3.11-venv`, dépôt `ppa:deadsnakes/ppa`)
- Docker et Docker Compose (`docker.io`, `docker-compose-v2`), utilisateur membre du groupe `docker`
- Microsoft ODBC Driver 18 for SQL Server (`msodbcsql18`, `unixodbc-dev`)

**Sur l'hôte Windows**

- SQL Server Express avec TCP/IP activé sur le port fixe 1433 et authentification mixte
- Règle de pare-feu entrante autorisant TCP 1433
- SSMS (pour exécuter les scripts du dossier `sql/`)

## Étapes d'exécution

### 1. Environnement Python

```bash
mkdir -p ~/mining-data-platform && cd ~/mining-data-platform
python3.11 -m venv .venv_lab
source .venv_lab/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python --version && kedro --version
```

### 2. Configuration

```bash
cp .env.example .env
chmod 600 .env
nano .env          # renseigner les mots de passe (MinIO et upl_etl)
```

Le fichier `.env` est exclu du dépôt par `.gitignore` et ne doit jamais être publié.

### 3. MinIO

```bash
docker compose up -d
docker compose ps
```

Créer les buckets (client `mcli` inclus dans l'image) :

```bash
docker exec upl-minio mcli alias set upl http://localhost:9000 upl_admin "<mot_de_passe>"
docker exec upl-minio mcli mb --ignore-existing upl/upl-bronze upl/upl-silver upl/upl-gold
```

Console web : `http://192.168.56.101:9001`

| Bucket | Couche | Rôle |
| --- | --- | --- |
| `upl-bronze` | Raw / Landing | Fichiers bruts reçus des sites, non modifiés |
| `upl-silver` | Cleaned / Standardized | Données nettoyées, typées et harmonisées |
| `upl-gold` | Curated / Analytics-ready | Données agrégées, prêtes pour l'analyse et le chargement dans l'entrepôt |

### 4. SQL Server (sur Windows, dans SSMS)

1. Ouvrir `sql/01_create_upl_dwh_upl_etl.sql`, remplacer `<MOT_DE_PASSE_FORT>`, exécuter (F5), puis fermer sans enregistrer.
2. Exécuter `sql/02_verification.sql` pour vérifier la base et le login.

Permissions prévues pour `upl_etl` sur `UPL_DWH` : `db_datareader`, `db_datawriter`,
`db_ddladmin`. Aucun droit `sysadmin` ni `db_owner`.

### 5. Tests

```bash
nc -zv 192.168.56.1 1433          # connectivité TCP Ubuntu -> SQL Server
python Scripts/test_minio.py      # disponibilité des 3 buckets
python Scripts/test_sqlserver.py  # connexion pyodbc avec upl_etl
```

## Sécurité

- Aucun mot de passe dans les scripts, le rapport, les captures ou le dépôt.
- Secrets uniquement dans `.env` (droits `600`, exclu par `.gitignore`).
- Connexion SQL Server chiffrée (`Encrypt=yes`). `TrustServerCertificate=yes` n'est
  utilisé qu'en laboratoire, car SQL Server Express utilise un certificat auto-signé.
- Image MinIO figée sur une version précise.
