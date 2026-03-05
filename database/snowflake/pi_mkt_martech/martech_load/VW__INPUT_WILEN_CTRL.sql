CREATE OR REPLACE VIEW MARTECH_LOAD.VW__INPUT_WILEN_CTRL AS
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__INPUT_WILEN_CTRL
* PURPOSE: INPUT VIEW FOR WILEN_CTRL
* FLD ID : 2
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-10    N. GAITHER        N/A             INITIAL VERSION
* 2023-06-06    N. GAITHER        TRVES-414       REMOVED NON-CR RELATED COLUMNS
*****************************************************************************************/
SELECT 
    SRC_CUST_ID
    ,INTLGNT_MAIL_BARCD_SRL_NBR
    ,SPERS_FST_NM
    ,SPERS_LST_NM
    ,SPERS_MIDL_NM
    ,SPERS_NM_SFX
    ,SPERS_STR_ADR_LN1
    ,SPERS_STR_ADR_LN2
    ,SPERS_STR_ADR_LN3
    ,SPERS_CTY
    ,SPERS_ST_CD
    ,MAIL_ADR_PST_5_CD
    ,ROW_CREAT_TS
FROM PI_MKT_ATTRIB_PROD.ATTRIB_T.MAIL_PRMT_CTL_INFO
;