CREATE OR REPLACE VIEW MARTECH_LOAD.VW__STG_WILEN_CTRL AS 
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__STG_WILEN_CTRL
* PURPOSE: TARGET LOAD VIEW FOR WILEN_CTRL
* FLD ID : 2
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-06-22    N. GAITHER        TRVES-232       INITIAL VERSION
*****************************************************************************************/
SELECT
    STG.SRC_CUST_ID
    ,STG.INTLGNT_MAIL_BARCD_SRL_NBR
    ,CR.INDIV_KEY
    ,CR.CR_ADDR_KEY
    ,NULLIF(CR.CR_HOUSEHOLD_KEY, '0') AS CR_HOUSEHOLD_KEY
    ,STG.ROW_CREAT_TS
    ,STG.FILE_ID
    ,STG.RECORD_ID
FROM MARTECH_LOAD.VW_STG_WILEN_CTRL STG
LEFT JOIN MARTECH_LOAD.VW_PARTY_CR_BATCH CR
ON STG.FILE_ID = CR.FILE_ID
AND STG.RECORD_ID = CR.RECORD_ID
;