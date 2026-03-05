CREATE OR REPLACE VIEW MARTECH_V.VW__PLW_QUOTE_TRN_PRD AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__PLW_QUOTE_TRN_PRD
* PURPOSE: view Share for QUOTE TRANSACTION PRODUCER
* FLD ID : 19
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           N/A             Initial version
* 2024-01-23    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_PLW_QUOTE_TRN_PRD TO VW__PLW_QUOTE_TRN_PRD
*****************************************************************************************/
SELECT QTP.QUOTE_SYSKEY
     , QTP.QUOTE_SQ_NBR
     , QTP.TRM_PRD_SRC_DT
     , QTP.TRM_PRD_CH_EFF_DT
     , QTP.TRN_SRC_CD
     , QTP.PLW_PROC_CD
     , QTP.ERR_SQ_NBR
     , QTP.PLW_CYC_DT
     , QTP.SUB_PRD_CD
     , QTP.NON_RES_PRD_IND
     , QTP.CS_PRD_LN1_COMM_RT
     , QTP.CS_PRD_LN2_COMM_RT
     , QTP.CS_PRD_LN3_COMM_RT
     , QTP.PRD_ROLE
     , QTP.SRVC_OFC_NBR
     , QTP.RPT_OFC_NBR
     , QTP.PT_PRD_LN1_COMM_RT
     , QTP.PT_PRD_LN2_COMM_RT
     , QTP.PT_PRD_LN3_COMM_RT
     , QTP.DIST_ID_CD
     , QTP.NINE_SRS_PRIN_ID
     , QTP.NINE_SRS_SUB_PRD
     , QTP.OVRIDE_OFC_NBR
     , QTP.CS_OFC_NBR
     , QTP.POL_SRVC_TYP_CD
     , QTP.BR_CD
     , QTP.MKT_IND
     , QTP.PRE_TAP_PRD_CD
     , QTP.PRE_TAP_SP_ACCT_CD
     , QTP.POL_PRD_CD
     , QTP.CS_PRD_CD
     , QTP.PT_PRD_CD
     , QTP.RTL_PRD_CD
     , QTP.SPCLPRD_CD
     , QTP.SP_CD
     , QTP.OVRIDE_PRD_CD
     , QTP.POL_PRD_NM
     , QTP.POL_MSTR_PRD_CD
     , QTP.POL_MSTR_PRD_NM
     , QTP.PDB_COMM_CALC_IND
     , QTP.AGCY_PRFRM_TIER_CD
  FROM PI_RPSTRY_PLW_PROD.PLW_T.QUOTE_TRN_PRD QTP
  JOIN MARTECH_V.VW__PLW_QUOTE_TRN QT
    ON QT.QUOTE_SYSKEY = QTP.QUOTE_SYSKEY
   AND QT.QUOTE_SQ_NBR = QTP.QUOTE_SQ_NBR
;