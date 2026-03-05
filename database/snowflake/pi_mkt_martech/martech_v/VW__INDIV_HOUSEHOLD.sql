CREATE OR REPLACE VIEW MARTECH_V.VW__INDIV_HOUSEHOLD AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__INDIV_HOUSEHOLD
* PURPOSE: VIEW SHARE FOR INDIV_HOUSEHOLD
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-08-01    N. GAITHER        TRVES-599       INITIAL VERSION
*****************************************************************************************/
SELECT CR_INDIV_KEY
     , CR_HOUSEHOLD_KEY
     , FILE_ID
     , RECORD_ID
     , CREATE_PROCESS_LOG_ID
     , UPDATE_PROCESS_LOG_ID
  FROM MARTECH_T.INDIV_HOUSEHOLD
;