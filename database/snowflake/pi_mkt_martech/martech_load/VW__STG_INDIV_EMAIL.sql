CREATE OR REPLACE VIEW MARTECH_LOAD.VW__STG_INDIV_EMAIL AS
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__STG_INDIV_EMAIL
* PURPOSE: VIEW TO LOAD INDIV_EMAIL TABLE
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER      JIRA         DESCRIPTION
* ----          ---------      ----         -----------
* 2023-04-27    N. GAITHER     N/A          INITIAL VERSION
*****************************************************************************************/
SELECT 
c.CR_INDIV_KEY
,e.EMAIL_KEY
,c.FILE_ID
,c.RECORD_ID
FROM MARTECH_LOAD.VW_PARTY_CR_BATCH  c
JOIN MARTECH_T.EMAIL e
ON   lower(c.EMAIL_ADDRESS) = e.orig_email_txt
WHERE c.EMAIL_ADDRESS IS NOT NULL
AND c.cr_indiv_key IS NOT NULL