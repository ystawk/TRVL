CREATE OR REPLACE VIEW MARTECH_V.VW__FMR_CMPGN_EMAIL AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__FMR_CMPGN_EMAIL
* PURPOSE: VIEW SHARE FOR FMR CAMPAIGN METADATA FOR EMAIL
* FLD ID : 40
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-04    Y. TAWK           N/A             INITIAL VERSION
* 2024-01-23    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_FMR_CAMPAIGN_EMAIL TO VW__FMR_CMPGN_EMAIL
*****************************************************************************************/
SELECT T.CMPGN_DIM_KEY
     , T.CMPGN_ID
     , T.CMPGN_ID_SQ_NBR
     , T.VEND_CMPGN_ID
     , T.EMAIL_TYP_CD
     , T.EMAIL_TYP_DESC
     , T.CREAT_TMPLT_NM
     , T.EMAIL_SBJ_LN
     , T.FROM_EMAIL_ADR
     , T.FROM_EMAIL_FRND_NM
     , T.CST_PER_EMAIL_ADVT_AMT
     , T.SRC_CMPGN_NM
  FROM PI_RPSTRY_FMR_PROD.FMR_T.CMPGN_EMAIL T
;