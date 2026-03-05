CREATE OR REPLACE VIEW MARTECH_V.VW__SHR_PLW_SPERS_QUOTE_ADDR AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__SHR_PLW_SPERS_QUOTE_ADDR
* PURPOSE: VIEW SHARE FOR PLW_SPERS_QUOTE_ADDR
* FLD ID : 64
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-05-24    N. GAITHER        TRVES-410       INITIAL VERSION
*****************************************************************************************/
SELECT 
    QUOTE_SPERS_SYSKEY
    ,SPERS_ADR_TYP
    ,SPERS_ADR_SRC_DT
    ,SPERS_ADR_CH_EFF_DT
    ,TRN_SRC_CD
    ,PLW_PROC_CD
    ,ERR_SQ_NBR
    ,PLW_CYC_DT
    ,SPERS_STR_ADR
    ,SPERS_CTY
    ,SPERS_ZIP_CD
    ,SPERS_TEL_NBR
    ,ADR_SCRB_CD
    ,SPERS_HSE_NBR
    ,SPERS_APT_NBR
    ,SPERS_PRE_DIR_CD
    ,SPERS_PST_DIR_CD
    ,SPERS_STR_SFX1
    ,SPERS_STR_SFX2
    ,SPERS_UNIT_DESG
    ,SPERS_CNTY
    ,SPERS_ST_CD
    ,SPERS_STR_ADR_LN2
    ,SPERS_RES_ADR_IND
FROM PI_RPSTRY_PLW_PROD.PLW_T.QUOTE_SPERS_ADR
WHERE CAST(PLW_CYC_DT AS DATE) >= CAST('2015-01-01' AS DATE)
;