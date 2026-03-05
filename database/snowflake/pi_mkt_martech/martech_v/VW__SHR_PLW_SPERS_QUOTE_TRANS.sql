CREATE OR REPLACE VIEW MARTECH_V.VW__SHR_PLW_SPERS_QUOTE_TRANS AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__SHR_PLW_SPERS_QUOTE_TRANS
* PURPOSE: view Share for PERSON QUOTE TRANSACTION
* FLD ID : 33
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-05-11    N. GAITHER        TRVES-304       Initial version
* 2023-06-26    Y.TAWK            N/A             ADDED TRN_SRC_DT to the view
*****************************************************************************************/
SELECT 
     QTS.QUOTE_SYSKEY
   , QTS.QUOTE_SQ_NBR
   , QTS.QUOTE_SPERS_SYSKEY
   , QTS.SPERS_ROLE_CD
   , QTS.TRM_SPERS_ESTB_DT
   , QTS.TRN_SRC_CD
   , QTS.PLW_PROC_CD
   , QTS.ERR_SQ_NBR
   , QTS.PLW_CYC_DT
   , QTS.SPERS_INIT_EFF_DT
   , QTS.SPERS_AGE
   , QTS.SPERS_MRTL_STS_CD
   , QTS.SPERS_FST_NM
   , QTS.SPERS_LST_NM
   , QTS.SPERS_NM
   , QTS.SPERS_DT_OF_BTH
   , QTS.SPERS_MIDL_INIT
   , QTS.SPERS_NM_SFX
   , QTS.SPERS_DESC
   , QTS.SPERS_OCP_CD
   , QTS.SPERS_OCP_DESC
   , QTS.SPERS_FIN_RESP_IND
   , QTS.SPERS_FIN_RESP_DT
   , QTS.SPERS_FIN_RESP_NBR
   , QTS.SPERS_GDR
   , QTS.SPERS_SOC_SEC_NBR
   , QTS.TRM_SPERS_SRC_DT
   , QTS.TRM_SPERS_CH_EFF_DT
   , QTS.SPERS_MIDL_NM
   , QTS.SPERS_NM_PRFX
   , QT.TRN_SRC_DT
  FROM PI_RPSTRY_PLW_PROD.PLW_T.QUOTE_TRN_SPERS QTS
  JOIN PI_MKT_MARTECH_DISC.MARTECH_V.VW__SHR_PLW_QUOTE_TRN QT
    ON QTS.QUOTE_SYSKEY = QT.QUOTE_SYSKEY
   AND QTS.QUOTE_SQ_NBR = QT.QUOTE_SQ_NBR
;