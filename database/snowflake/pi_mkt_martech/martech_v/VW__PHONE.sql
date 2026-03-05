CREATE OR REPLACE VIEW MARTECH_V.VW__PHONE AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__PHONE
* PURPOSE: VIEW SHARE FOR PHONE
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-08-01    N. GAITHER        TRVES-599       INITIAL VERSION
*****************************************************************************************/
SELECT PHONE_KEY
     , PHONE_NUM
     , PHONE_EXTENSION
     , INVALID_FMT_IND
     , ORIG_PHONE_NUM
     , FILE_ID
     , RECORD_ID
     , CREATE_PROCESS_LOG_ID
     , UPDATE_PROCESS_LOG_ID
  FROM MARTECH_T.PHONE
;