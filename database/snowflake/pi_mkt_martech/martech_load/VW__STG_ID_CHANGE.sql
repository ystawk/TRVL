CREATE OR REPLACE VIEW MARTECH_LOAD.VW__STG_CR_ID_CHANGE AS
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__STG_CR_ID_CHANGE
* PURPOSE: VW__STG_CR_ID_CHANGE must be created before cr tables mdb load
* FLD ID : n/a
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-01-03    C. Palmer         N/A             INITIAL VERSION
*****************************************************************************************/
SELECT CAST('I' AS VARCHAR(1)) AS ID_TYPE
     , CAST(NID AS VARCHAR(100)) AS OLD_ID
     , CAST(MASTER_ID AS VARCHAR(100)) AS NEW_ID
     , CAST('' AS VARCHAR(100)) AS ORIG_NEW_ID
     , CAST(NULL AS INT) AS CREE_RUN_ID
     , CAST('KB' AS VARCHAR(5)) AS CR_PLATFORM
     , CURRENT_DATE AS CREATE_DATE
  FROM MARTECH_MID_LOAD.LKP_MASTER
 WHERE ID_CHANGE_FLAG = TRUE
;