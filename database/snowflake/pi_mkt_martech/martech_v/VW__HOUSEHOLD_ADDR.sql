CREATE OR REPLACE VIEW MARTECH_V.VW__HOUSEHOLD_ADDR AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__HOUSEHOLD_ADDR
* PURPOSE: VIEW SHARE FOR HOUSEHOLD_ADDR
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-08-01    N. GAITHER        TRVES-599       INITIAL VERSION
*****************************************************************************************/
SELECT CR_HOUSEHOLD_KEY
     , CR_ADDR_KEY
     , FILE_ID
     , RECORD_ID
     , CREATE_PROCESS_LOG_ID
     , UPDATE_PROCESS_LOG_ID
  FROM MARTECH_T.HOUSEHOLD_ADDR
;