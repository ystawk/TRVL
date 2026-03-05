create or replace view MARTECH_LOAD.VW__STG_HOUSEHOLD as
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__STG_HOUSEHOLD
* PURPOSE: VIEW TO LOAD HOUSEHOLD TABLE
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER      JIRA         DESCRIPTION
* ----          ---------      ----         -----------
* 2023-04-27    N. GAITHER     N/A          INITIAL VERSION
* 2023-06-21    N. GAITHER     TRVES-447    REMOVING '0' CR_HOUSEHOLD_KEYS
*****************************************************************************************/
SELECT
c.cr_household_key
,c.last_name
,c.file_id
,c.record_id
FROM MARTECH_LOAD.VW_PARTY_CR_BATCH c
WHERE c.last_name IS NOT NULL
AND NVL(c.cr_household_key,'0') != '0';