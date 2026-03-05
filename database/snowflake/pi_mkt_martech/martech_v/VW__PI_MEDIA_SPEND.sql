CREATE OR REPLACE VIEW MARTECH_V.VW__PI_MEDIA_SPEND AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__PI_MEDIA_SPEND
* PURPOSE: VIEW SHARE FOR PI_CONSUMER_MEDIA_SPEND.
* FLD ID : 
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-07-12    Y. TAWK           TRVES-533       INITIAL VERSION
* 2024-01-23    A. WHITE          TRVES-606       RENAME VIEW VW__PI_CONSUMER_MEDIA_SPEND TO VW__PI_MEDIA_SPEND
*****************************************************************************************/
SELECT MEDIA_TYPE
     , MONTH_NBR
     , YEAR_NBR
     , QUARTER
     , SPEND_AMT
     , FILE_ID
     , RECORD_ID
     , CREATE_PROCESS_LOG_ID
     , UPDATE_PROCESS_LOG_ID
FROM MARTECH_T.PI_CONSUMER_BRIDGE_MEDIA_SPEND
;