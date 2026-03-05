CREATE OR REPLACE VIEW MARTECH_V.VW__FMR_DIALOGTECH_ACT AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__FMR_DIALOGTECH_ACT
* PURPOSE: VIEW SHARE FOR FMR CAMPAIGN METADATA
* FLD ID : 37
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-04    Y. TAWK           N/A             INITIAL VERSION
* 2024-01-23    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_FMR_DIALOGTECH_ACT TO VW__FMR_DIALOGTECH_ACT
*****************************************************************************************/
SELECT T.VEND_CALL_SESS_ID
     , T.DIALOGTECH_SRC_DT
     , T.FMR_SRC_CD
     , T.FMR_CYC_DT
     , T.FMR_UPDT_CYC_DT
     , T.CMPGN_DIM_KEY
     , T.VEND_ACT_TYP_CD
     , T.CALL_INTAC_TYP_NM
     , T.TOLL_FREE_NBR_LBL_NM
     , T.VEND_PUBL_TOLL_FREE_NBR
     , T.ANI
     , T.VEND_CALL_DUR_MNT
     , T.CALL_RTE_DUR_MNT
     , T.VEND_TRNSF_CALL_DUR_MNT
     , T.TOLL_FREE_NBR
     , T.CALL_DEVC_TYP_DESC
     , T.MACH_ID
     , T.VEND_COOKIE_ID
     , T.GOOG_CLI_ID
     , T.CLCK_INTAC_ID
     , T.VEND_PUBL_TFN_POOL_CPCY_IND
     , T.VEND_PUBL_TFN_POOL_NM
     , T.VEND_RULE_REPL_TXT
     , T.LND_PG_URL
     , T.CMPGN_SP_ID
     , T.WEB_ADVT_AD_ID
     , T.WEB_ADVT_PL_ID
     , T.USER_COOKIE_ID
     , T.RING_DUR_SEC
     , T.CALL_TRNSF_STS_CD
     , T.URL_PARM_CALL_ACT_TXT
     , T.DOM_CALL_ACT_TXT
     , T.SRCH_TRM_CALL_ACT_TXT
     , T.URL_PARM_KEYWD_CALL_ACT_TXT
     , T.WEB_DEVC_TYP_DESC
     , T.WEB_DEVC_DESC
     , T.WEB_PG_TITL_TXT
     , T.WEB_WIN_CMPGN_DIM_KEY
     , T.WEB_ADVT_BUY_ID
     , T.WEB_ADVT_UI_CREAT_ID
     , T.CMPGN_UPDT_PASS_SQ_NM
  FROM PI_RPSTRY_FMR_PROD.FMR_T.DIALOGTECH_ACT T
;