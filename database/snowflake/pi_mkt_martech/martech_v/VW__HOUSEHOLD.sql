CREATE OR REPLACE VIEW MARTECH_V.VW__HOUSEHOLD AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__HOUSEHOLD
* PURPOSE: VIEW SHARE FOR HOUSEHOLD
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-08-01    N. GAITHER        TRVES-599       INITIAL VERSION
*****************************************************************************************/
SELECT CR_HOUSEHOLD_KEY
     , LAST_NAME
     , FILE_ID
     , RECORD_ID
     , CREATE_PROCESS_LOG_ID
     , UPDATE_PROCESS_LOG_ID
  FROM MARTECH_T.HOUSEHOLD
;