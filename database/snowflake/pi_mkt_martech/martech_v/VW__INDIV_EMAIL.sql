CREATE OR REPLACE VIEW MARTECH_V.VW__INDIV_EMAIL AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__INDIV_EMAIL
* PURPOSE: VIEW SHARE FOR INDIV_EMAIL
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-08-01    N. GAITHER        TRVES-599       INITIAL VERSION
*****************************************************************************************/
SELECT CR_INDIV_KEY
     , EMAIL_KEY
     , FILE_ID
     , RECORD_ID
     , CREATE_PROCESS_LOG_ID
     , UPDATE_PROCESS_LOG_ID
  FROM MARTECH_T.INDIV_EMAIL
;