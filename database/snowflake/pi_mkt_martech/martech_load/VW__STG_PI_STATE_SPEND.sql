CREATE OR REPLACE VIEW MARTECH_LOAD.VW__STG_PI_STATE_SPEND AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__STG_PI_STATE_SPEND
* PURPOSE: STAGE TO LOAD TABLE PI_STATE_SPEND
* FLD ID : 53
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           249             Initial version
*****************************************************************************************/
SELECT SS.SPEND_TYPE
     , SS.DATE_OF_SPEND
     , SS.MARKETING_METHOD
     , SS.MARKETING_MEDIA
     , SS.STATE_CD
     , SS.TAB_NAME 
     , SS.MONTH_NBR 
     , SS.QUARTER
     , SS.YEAR_NBR 
     , SS.SPEND_AMT
     , SS.WINNER_CAMPAIGN_MARKETING_METHOD
     , SS.WINNER_CAMPAIGN_MARKETING_MEDIA_TYPE
     , SS.FILE_ID 
     , SS.RECORD_ID O
  FROM MARTECH_LOAD.VW_STG_PI_STATE_SPEND SS
;