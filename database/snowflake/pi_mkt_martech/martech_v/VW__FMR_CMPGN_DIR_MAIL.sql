CREATE OR REPLACE VIEW MARTECH_V.VW__FMR_CMPGN_DIR_MAIL AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__FMR_CMPGN_DIR_MAIL
* PURPOSE: VIEW SHARE FOR FMR CAMPAIGN METADATA FOR DM
* FLD ID : 39
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-04    Y. TAWK           N/A             INITIAL VERSION
* 2024-01-23    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_FMR_CAMPAIGN_DM TO VW__FMR_CMPGN_DIR_MAIL
*****************************************************************************************/
SELECT T.CMPGN_DIM_KEY
     , T.CMPGN_ID
     , T.CMPGN_ID_SQ_NBR
     , T.MAIL_ADVT_TYP_CD
     , T.MAIL_ADVT_TYP_DESC
     , T.MAIL_ADVT_CREAT_CONC_NM
     , T.MAIL_ADVT_CREAT_DESC
     , T.MAIL_ADVT_CREAT_CD
     , T.CST_PER_MAIL_ADVT_AMT
     , T.MAIL_ADVT_CREAT_TST_CD
     , T.FLGT_NBR
     , T.VEND_CMPGN_ID
     , T.MAIL_ADVT_CREAT_TST_IND
     , T.MAIL_ADVT_CREAT_CTL_CD
  FROM PI_RPSTRY_FMR_PROD.FMR_T.CMPGN_DIR_MAIL T
;