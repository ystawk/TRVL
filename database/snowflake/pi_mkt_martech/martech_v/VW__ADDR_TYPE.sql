CREATE OR REPLACE VIEW MARTECH_V.VW__ADDR_TYPE AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__ADDR_TYPE
* PURPOSE: VIEW SHARE FOR ADDR_TYPE
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-08-01    N. GAITHER        TRVES-599       INITIAL VERSION
*****************************************************************************************/
SELECT ADDR_TYPE_CODE
     , ADDR_TYPE_DESC
  FROM MARTECH_T.ADDR_TYPE
;