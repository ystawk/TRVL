CREATE OR REPLACE VIEW MARTECH_LOAD.VW__INPUT_MDM_AGENT AS
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__INPUT_MDM_AGENT
* PURPOSE: INPUT VIEW FOR MDM_AGENT
* FLD ID : 62
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-10    N. GAITHER        N/A             INITIAL VERSION
* 2023-06-06    N. GAITHER        TRVES-414       REMOVED NON-CDI RELATED COLUMNS
*****************************************************************************************/
SELECT AGCY_INDV_ID
    ,FULL_NM
    ,FST_NM
    ,LST_NM
    ,MIDL_NM
    ,NM_PRFX
    ,NM_SUFX
    ,DOB
    ,RES_ADDR_LN_1_TXT
    ,RES_ADDR_LN_2_TXT
    ,RES_ADDR_CTY_NM
    ,RES_ADDR_ST_CD
    ,RES_ADDR_ZIP5_CD
    ,BUS_TEL_NBR
    ,MBL_TEL_NBR
    ,OTHTEL_NBR
    ,EMAIL_ADDR_TXT
    ,PERS_LST_UPDT_DT
FROM EDA_AGCY_MDM_PROD.AGCY_MDM_T.AGCY_INDV_CNTC_VIEW
WHERE TST_IND <> 'Y'
;