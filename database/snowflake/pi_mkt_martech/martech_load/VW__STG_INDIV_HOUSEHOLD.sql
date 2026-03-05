CREATE OR REPLACE VIEW MARTECH_LOAD.VW__STG_INDIV_HOUSEHOLD AS
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__STG_INDIV_HOUSEHOLD
* PURPOSE: VIEW TO LOAD INDIV_HOUSEHOLD TABLE
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER      JIRA         DESCRIPTION
* ----          ---------      ----         -----------
* 2023-04-27    N. GAITHER     N/A          INITIAL VERSION
* 2023-06-21    N. GAITHER     TRVES-447    REMOVING '0' CR_HOUSEHOLD_KEYS
* 2023-06-21    N. GAITHER     TRVES-447    REMOVING '0' CR_HOUSEHOLD_KEYS
* 2023-07-13    Y. TAWK        N/A          ADD LAST_NAME NOT NULL CONDITION. TO AVOID ORPHAN SITUATION
*****************************************************************************************/
SELECT C.CR_INDIV_KEY
     , C.CR_HOUSEHOLD_KEY
     , C.FILE_ID
     , C.RECORD_ID
  FROM MARTECH_LOAD.VW_PARTY_CR_BATCH C
 WHERE C.CR_INDIV_KEY IS NOT NULL
   AND C.LAST_NAME IS NOT NULL
   AND NVL(C.CR_HOUSEHOLD_KEY,'0') != '0'
;