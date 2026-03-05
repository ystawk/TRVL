CREATE OR REPLACE VIEW MARTECH_V.VW__EMAIL AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__EMAIL
* PURPOSE: VIEW SHARE FOR EMAIL
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-08-01    N. GAITHER        TRVES-599       INITIAL VERSION
*****************************************************************************************/
SELECT EMAIL_KEY
     , EMAIL_TXT
     , DOMAIN_NAME
     , INVALID_FMT_IND
     , ORIG_EMAIL_TXT
     , FILE_ID
     , RECORD_ID
     , CREATE_PROCESS_LOG_ID
     , UPDATE_PROCESS_LOG_ID
  FROM MARTECH_T.EMAIL
;