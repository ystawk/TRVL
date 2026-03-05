CREATE OR REPLACE VIEW MARTECH_V.VW__SHR_PLW_SPERS_ADDR_HS AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__SHR_PLW_SPERS_ADDR_HS
* PURPOSE: VIEW SHARE FOR PLW_SPERS_ADDR_HS
* FLD ID : 32
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-05-24    N. GAITHER        TRVES-410       INITIAL VERSION
* 2023-07-10    N. GAITHER        TRVES-549       ADDED PLW_CYC_DT AND ROW_OFS_CYC_DT
*****************************************************************************************/
SELECT 
    AH.SPERS_SYSKEY
    ,AH.SPERS_ADR_HS_SQ_NBR
    ,AH.SPERS_ADR_TYP
    ,AH.SPERS_ADR_SRC_DT
    ,AH.SPERS_ADR_CH_EFF_DT
    ,AH.TRN_SRC_CD
    ,AH.PLW_PROC_CD
    ,AH.ERR_SQ_NBR
    ,AH.PLW_CYC_DT
    ,AH.ROW_OFS_SRC_DT
    ,AH.ROW_OFS_EFF_DT
    ,AH.ROW_OFS_CYC_DT
    ,AH.SPERS_STR_ADR
    ,AH.SPERS_CTY
    ,AH.SPERS_ST_CD
    ,AH.SPERS_ZIP_CD
    ,AH.SPERS_TEL_NBR
    ,AH.ADR_SCRB_CD
    ,AH.SPERS_HSE_NBR
    ,AH.SPERS_APT_NBR
    ,AH.SPERS_STR_SFX1
    ,AH.SPERS_STR_SFX2
    ,AH.SPERS_PRE_DIR_CD
    ,AH.SPERS_PST_DIR_CD
    ,AH.SPERS_UNIT_DESG
    ,AH.SPERS_STR_ADR_LN2
    ,AH.SPERS_CNTY
    ,AH.SPERS_PRSE_STR_NM
    ,AH.SPERS_RES_ADR_IND
FROM PI_RPSTRY_PLW_PROD.PLW_T.SPERS_ADR_HS AH
;