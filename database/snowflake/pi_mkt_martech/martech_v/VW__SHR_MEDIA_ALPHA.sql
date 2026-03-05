CREATE OR REPLACE VIEW MARTECH_V.VW__SHR_MEDIA_ALPHA AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__SHR_MEDIA_ALPHA
* PURPOSE: VIEW SHARE FOR FMR MEDIA ALPHA
* FLD ID : 1
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-10    Y. TAWK           N/A             INITIAL VERSION
*****************************************************************************************/
SELECT T.PROS_EXTR_EXPOR_SRVC_TKN_ID
     , T.PROS_EXTR_EXPOR_SRCH_ID
     , T.PROS_EXTR_EXPOR_TKN_ID
     , T.PROS_EXTR_EXPOR_DT_TMSTMP
     , T.PROS_EXTR_EXPOR_ST_NM
     , T.PROS_EXTR_EXPOR_ZIP
     , T.PROS_EXTR_EXPOR_PRDCT_NM
     , T.PROS_EXTR_EXPOR_PL_ID
     , T.PROS_EXTR_EXPOR_PL_NM
     , T.PROS_EXTR_EXPOR_CLCK_CNT
     , T.PROS_EXTR_EXPOR_CLCK_RVNU_AMT
     , T.PROS_EXTR_EXPOR_SRV_MKT_NM
     , T.PROS_EXTR_EXPOR_SRV_MKT_ID
     , T.CMPGN_PRD_CD
     , T.PROS_EXTR_EXPOR_PUBLR_NM
     , T.PROS_EXTR_EXPOR_ENVIR_NM
  FROM PI_MKT_ATTRIB_PROD.ATTRIB_T.PROS_EXTR_EXPOR_TRN T
;