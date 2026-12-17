/* =====================================================================
   UPL Mining Data Platform - LAB-01
   Requetes de verification (captures 11 et 12). Aucune ne montre de secret.
   ===================================================================== */

-- Capture 11 : base UPL_DWH creee et en ligne
SELECT name               AS base,
       state_desc         AS etat,
       recovery_model_desc AS mode_recuperation,
       create_date        AS date_creation
FROM sys.databases
WHERE name = N'UPL_DWH';
GO

-- Capture 12 : login upl_etl configure (sans mot de passe)
SELECT name                  AS login,
       type_desc             AS type_authentification,
       is_disabled           AS desactive,
       default_database_name AS base_par_defaut,
       is_policy_checked     AS politique_mdp_appliquee,
       create_date           AS date_creation
FROM sys.sql_logins
WHERE name = N'upl_etl';
GO

USE UPL_DWH;
GO
SELECT u.name AS utilisateur,
       r.name AS role_attribue
FROM sys.database_role_members rm
JOIN sys.database_principals r ON rm.role_principal_id   = r.principal_id
JOIN sys.database_principals u ON rm.member_principal_id = u.principal_id
WHERE u.name = N'upl_etl'
ORDER BY r.name;
GO
