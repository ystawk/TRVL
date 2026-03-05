   CREATE OR REPLACE VIEW MARTECH_V.VW__FMR_CMPGN AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__FMR_CMPGN
* PURPOSE: VIEW SHARE FOR FMR CAMPAIGN METADATA FOR DM, EMAIL, PHONE
* FLD ID : 38
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-04    Y. TAWK           N/A             INITIAL VERSION
* 2024-01-23    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_FMR_CAMPAIGN TO VW__FMR_CMPGN
*****************************************************************************************/
SELECT T.CMPGN_DIM_KEY
     , T.FMR_SRC_CD
     , T.FMR_CYC_DT
     , T.FMR_UPDT_CYC_DT
     , T.CMPGN_ID
     , T.CMPGN_ID_SQ_NBR
     , T.CMPGN_NM
     , T.CMPGN_SUB_NM
     , T.CMPGN_SQ_EFF_DT
     , T.CMPGN_SQ_EXP_DT
     , T.MKT_OBJ_CD
     , T.CMPGN_VEND_NM
     , T.CMPGN_MKT_MTHD_CD
     , T.CMPGN_MKT_MEDIA_TYP_CD
     , T.CMPGN_MKT_MEDIA_CD
     , T.INTGR_MKT_PGM_CD
     , T.CMPGN_TGT_LOB_CD
     , T.CMPGN_TGT_PRDCT_CD
     , T.CMPGN_CHNL_CD
     , T.CMPGN_TGT_SEG_CD
     , T.CMPGN_TGT_GEO_TXT
     , T.CMPGN_SP_ID
     , T.CMPGN_PRD_CD
     , T.CMPGN_TOLL_FREE_NBR
     , T.LND_PG_URL
     , T.CMPGN_TGT_DEVC_TYP_CD
     , T.CMPGN_DIV_CD
     , T.CMPGN_INCNT_NM
     , T.CMPGN_INCNT_DESC
  FROM PI_RPSTRY_FMR_PROD.FMR_T.CMPGN T
 WHERE UPPER (T.FMR_SRC_CD) = 'BIZ'
;