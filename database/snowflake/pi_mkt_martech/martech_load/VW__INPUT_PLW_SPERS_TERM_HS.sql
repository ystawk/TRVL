CREATE OR REPLACE VIEW MARTECH_LOAD.VW__INPUT_PLW_SPERS_TERM_HS AS 
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__INPUT_PLW_SPERS_TERM_HS
* PURPOSE: INPUT VIEW FOR PLW_SPERS_TERM_HS
* FLD ID : 31
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-10    N. GAITHER        N/A             INITIAL VERSION
* 2023-06-06    N. GAITHER        TRVES-414       REMOVED NON-CR RELATED COLUMNS
* 2023-07-05    N. GAITHER        TRVES-543       RE-ADDED TRM_SPERS_SRC_DT
*****************************************************************************************/
SELECT 
    PLW_POL_SYSKEY
    ,TRM_SQ_NBR
    ,SPERS_SYSKEY
    ,SPERS_ROLE_CD
    ,TRM_SPERS_HS_SQ_NBR
    ,TRM_SPERS_SRC_DT
    ,PLW_CYC_DT
    ,ROW_OFS_CYC_DT
    ,OFS_PROC_CD
    ,SPERS_FST_NM
    ,SPERS_LST_NM
    ,SPERS_NM
    ,SPERS_DT_OF_BTH
    ,SPERS_NM_SFX
    ,SPERS_MIDL_NM
    ,SPERS_NM_PRFX
FROM PI_RPSTRY_PLW_PROD.PLW_T.TRM_SPERS_HS
WHERE PLW_POL_SYSKEY > 0
;