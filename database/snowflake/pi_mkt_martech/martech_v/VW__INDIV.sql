CREATE OR REPLACE VIEW MARTECH_V.VW__INDIV AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__INDIV
* PURPOSE: VIEW SHARE FOR INDIV
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-08-01    N. GAITHER        TRVES-599       INITIAL VERSION
*****************************************************************************************/
SELECT CR_INDIV_KEY
     , INDIV_KEY
     , TITLE
     , PREFIX_NAME
     , FIRST_NAME
     , MIDDLE_NAME
     , LAST_NAME
     , SUFFIX_NAME
     , DOB
     , INVALID_DOB_IND
     , VULGAR_NAME_IND
     , DECEASED_IND
     , FILE_ID
     , RECORD_ID
     , CREATE_PROCESS_LOG_ID
     , UPDATE_PROCESS_LOG_ID
  FROM MARTECH_T.INDIV
;