CREATE OR REPLACE VIEW MARTECH_V.VW__INDIV_ADDR AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__INDIV_ADDR
* PURPOSE: VIEW SHARE FOR INDIV_ADDR
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-08-01    N. GAITHER        TRVES-599       INITIAL VERSION
*****************************************************************************************/
SELECT CR_INDIV_KEY
     , CR_ADDR_KEY
     , ADDR_TYPE_CODE
     , COA_IND
     , US_NCOA_MOVE_TYPE
     , US_NCOA_MOVE_CD
     , US_NCOA_MOVE_DATE
     , DMA_PANDER_IND
     , FILE_ID
     , RECORD_ID
     , CREATE_PROCESS_LOG_ID
     , UPDATE_PROCESS_LOG_ID
  FROM MARTECH_T.INDIV_ADDR
;