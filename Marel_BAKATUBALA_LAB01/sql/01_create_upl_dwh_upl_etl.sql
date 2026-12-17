/* =====================================================================
   UPL Mining Data Platform - LAB-01
   Creation de la base UPL_DWH et configuration du login upl_etl.

   Execution : SSMS, connecte a .\SQLEXPRESS en authentification Windows.
   Avant execution : remplacer <MOT_DE_PASSE_FORT> par un mot de passe fort
   (8 caracteres minimum, majuscule, minuscule, chiffre, symbole).
   Ne jamais enregistrer ce fichier avec le vrai mot de passe.
   ===================================================================== */

-- 1. Base de donnees de l'entrepot
IF DB_ID(N'UPL_DWH') IS NULL
    CREATE DATABASE UPL_DWH;
GO

-- 2. Login SQL du processus ETL (authentification SQL Server)
IF SUSER_ID(N'upl_etl') IS NULL
    CREATE LOGIN upl_etl
        WITH PASSWORD = N'<MOT_DE_PASSE_FORT>',
             DEFAULT_DATABASE = UPL_DWH,
             CHECK_POLICY = ON,
             CHECK_EXPIRATION = OFF;
GO

-- 3. Utilisateur dans UPL_DWH et permissions prevues
--    db_datareader : lire les tables de l'entrepot
--    db_datawriter : charger les donnees (INSERT / UPDATE / DELETE)
--    db_ddladmin   : creer les tables de staging et les tables du modele
--    Aucun droit sysadmin ni db_owner (principe du moindre privilege).
USE UPL_DWH;
GO
IF USER_ID(N'upl_etl') IS NULL
    CREATE USER upl_etl FOR LOGIN upl_etl;
GO
ALTER ROLE db_datareader ADD MEMBER upl_etl;
ALTER ROLE db_datawriter ADD MEMBER upl_etl;
ALTER ROLE db_ddladmin  ADD MEMBER upl_etl;
GO
