CREATE OR REPLACE VIEW MARTECH_V.VW__PI_STATE_SPEND AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__PI_STATE_SPEND
* PURPOSE: VIEW SHARE FOR PI_STATE_SPEND.
* FLD ID : 
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-07-12    Y. TAWK           TRVES-532       INITIAL VERSION
*****************************************************************************************/
SELECT SPEND_TYPE
     , DATE_OF_SPEND
     , MARKETING_METHOD
     , MARKETING_MEDIA
     , STATE_CD
     , TAB_NAME
     , MONTH_NBR
     , QUARTER
     , YEAR_NBR
     , SPEND_AMT
     , WINNER_CAMPAIGN_MARKETING_METHOD
     , WINNER_CAMPAIGN_MARKETING_MEDIA_TYPE
     , FILE_ID
     , RECORD_ID
     , CREATE_PROCESS_LOG_ID
     , UPDATE_PROCESS_LOG_ID
  FROM MARTECH_T.PI_STATE_SPEND
;