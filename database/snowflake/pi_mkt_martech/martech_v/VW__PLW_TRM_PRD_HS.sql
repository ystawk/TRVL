CREATE OR REPLACE VIEW MARTECH_V.VW__PLW_TRM_PRD_HS AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__PLW_TRM_PRD_HS
* PURPOSE: view Share for POLICY PRODUCER HISTORY
* FLD ID : 27
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           N/A             Initial version
* 2023-07-12    N. Gaither        TRVES-559       Changed Updated Source View Name
* 2024-01-24    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_PLW_POLICY_PRODUCER_HIST TO VW__PLW_TRM_PRD_HS
*****************************************************************************************/
SELECT PPH.PLW_POL_SYSKEY
     , PPH.TRM_SQ_NBR
     , PPH.TRM_PRD_HS_SQ_NBR
     , PPH.TRM_PRD_SRC_DT
     , PPH.TRM_PRD_CH_EFF_DT
     , PPH.TRN_SRC_CD
     , PPH.PLW_PROC_CD
     , PPH.ERR_SQ_NBR
     , PPH.PLW_CYC_DT
     , PPH.ROW_OFS_SRC_DT
     , PPH.ROW_OFS_EFF_DT
     , PPH.ROW_OFS_CYC_DT
     , PPH.POL_PRD_CD
     , PPH.RTL_PRD_CD
     , PPH.SP_CD
     , PPH.SPCLPRD_CD
     , PPH.CS_PRD_CD
     , PPH.PT_PRD_CD
     , PPH.SUB_PRD_CD
     , PPH.NON_RES_PRD_IND
     , PPH.CS_PRD_LN1_COMM_RT
     , PPH.CS_PRD_LN2_COMM_RT
     , PPH.CS_PRD_LN3_COMM_RT
     , PPH.PRD_ROLE
     , PPH.SRVC_OFC_NBR
     , PPH.RPT_OFC_NBR
     , PPH.PT_PRD_LN1_COMM_RT
     , PPH.PT_PRD_LN2_COMM_RT
     , PPH.PT_PRD_LN3_COMM_RT
     , PPH.DIST_ID_CD
     , PPH.OVRIDE_PRD_CD
     , PPH.NINE_SRS_PRIN_ID
     , PPH.NINE_SRS_SUB_PRD
     , PPH.OVRIDE_OFC_NBR
     , PPH.CS_OFC_NBR
     , PPH.POL_SRVC_TYP_CD
     , PPH.BR_CD
     , PPH.MKT_IND
     , PPH.PRE_TAP_PRD_CD
     , PPH.PRE_TAP_SP_ACCT_CD
     , PPH.PDB_COMM_CALC_IND
     , PPH.AGCY_PRFRM_TIER_CD
  FROM PI_RPSTRY_PLW_PROD.PLW_T.TRM_PRD_HS PPH
  JOIN MARTECH_V.VW__PLW_TRM PT
    ON PT.PLW_POL_SYSKEY = PPH.PLW_POL_SYSKEY
   AND PT.TRM_SQ_NBR = PPH.TRM_SQ_NBR
;