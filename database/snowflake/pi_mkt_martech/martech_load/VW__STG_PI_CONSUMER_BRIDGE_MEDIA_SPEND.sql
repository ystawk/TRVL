CREATE OR REPLACE VIEW MARTECH_LOAD.VW__STG_PI_CONSUMER_BRIDGE_MEDIA_SPEND AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__STG_PI_CONSUMER_BRIDGE_MEDIA_SPEND
* PURPOSE: STAGE TO LOAD TABLE PI_CONSUMER_BRIDGE_MEDIA_SPEND
* FLD ID : 54
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           250             Initial version
* 2023-07-25    N. GAITHER        TRVES-591       REMOVED RECORD_ID ALIAS O
*****************************************************************************************/
SELECT SS.MEDIA_TYPE
     , SS.MONTH_NBR
     , SS.YEAR_NBR
     , SS.QUARTER 
     , SS.SPEND_AMT
     , SS.FILE_ID 
     , SS.RECORD_ID
  FROM MARTECH_LOAD.VW_STG_PI_CONSUMER_BRIDGE_MEDIA_SPEND SS
;