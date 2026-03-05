CREATE OR REPLACE VIEW MARTECH_LOAD.VW__INPUT_PLW_SPERS_QUOTE_PERSON AS 
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__INPUT_PLW_SPERS_QUOTE_PERSON
* PURPOSE: INPUT VIEW FOR PLW_SPERS_QUOTE_PERSON
* FLD ID : 63
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-10    N. GAITHER        TRVES-39        INITIAL VERSION
* 2023-06-06    N. GAITHER        TRVES-414       REMOVED NON-CR RELATED COLUMNS
*****************************************************************************************/
SELECT QUOTE_SPERS_SYSKEY
     , SPERS_FST_NM
     , SPERS_LST_NM
     , SPERS_NM
     , PLW_CYC_DT
     , SPERS_DT_OF_BTH
     , SPERS_NM_SFX
     , SPERS_MIDL_NM
     , SPERS_NM_PRFX
  FROM PI_RPSTRY_PLW_PROD.PLW_T.QUOTE_SPERS
  WHERE CAST(PLW_CYC_DT AS DATE) >= CAST('2015-01-01' AS DATE)