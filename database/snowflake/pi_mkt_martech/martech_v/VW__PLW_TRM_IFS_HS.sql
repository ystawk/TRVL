CREATE OR REPLACE VIEW MARTECH_V.VW__PLW_TRM_IFS_HS AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__PLW_TRM_IFS_HS
* PURPOSE: view Share for POLICY TERM IFS HISTORY
* FLD ID : 28
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           N/A             Initial version
* 2023-07-12    N. Gaither        TRVES-559       Changed Updated Source View Name
* 2024-01-24    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_PLW_POLICY_TERM_IFS_HIST TO VW__PLW_TRM_IFS_HS
*****************************************************************************************/
SELECT TIH.PLW_POL_SYSKEY
     , TIH.TRM_SQ_NBR
     , TIH.IFS_TYP_CD
     , TIH.TRM_IFS_HS_SQ_NBR
     , TIH.SPERS_SYSKEY
     , TIH.TRM_IFS_SRC_DT
     , TIH.TRM_IFS_CH_EFF_DT
     , TIH.IFS_ORDR_DT
     , TIH.TRN_SRC_CD
     , TIH.PLW_PROC_CD
     , TIH.ERR_SQ_NBR
     , TIH.PLW_CYC_DT
     , TIH.ROW_OFS_SRC_DT
     , TIH.ROW_OFS_EFF_DT
     , TIH.ROW_OFS_CYC_DT
     , TIH.IFS_VEND_MDL
     , TIH.IFS_VEND_CD
     , TIH.IFS
     , TIH.IFS_RSN1
     , TIH.IFS_RSN2
     , TIH.IFS_RSN3
     , TIH.IFS_RSN4
     , TIH.IFS_DISP
     , TIH.IFS_REJ_TAG
     , TIH.IFS_REF_NBR
     , TIH.IFS_RNG_LTR
     , TIH.IFS_FCT
     , TIH.IFS_NBP_LTR_CD
     , TIH.IFS_ALPH
     , TIH.CW_ISCR_ALPH
     , TIH.INS_SCOR_MDL_CD
     , TIH.INS_SCOR_DERIV_SRC_CD
     , TIH.INS_SCOR_ACQN_MTHD_CD
     , TIH.INS_SCOR_MNL_ENT_USER_ID
     , TIH.ISCR_TIER_GRP_CD
     , TIH.CAP_ISCR_TIER_GRP_CD
     , TIH.SUPL_ISCR
     , TIH.SUPL_ISCR_RSN1
     , TIH.SUPL_ISCR_RSN2
     , TIH.SUPL_ISCR_RSN3
     , TIH.SUPL_ISCR_RSN4
     , TIH.SUPL_ISCR_ALPH
     , TIH.SUPL_ISCR_DERIV_SRC_CD
     , TIH.SUPL_ISCR_MDL_CD
     , TIH.SUPL_ISCR_VEND_CD
     , TIH.SUPL_ISCR_ORDR_TMSTMP
     , TIH.SUPL_ISCR_RCV_DT
     , TIH.SUPL_ISCR_NBP_LTR_CD
     , TIH.SUPL_ISCR_NBP_VEND_CD
     , TIH.SUPL_ISCR_RPT_TYP_CD
     , TIH.SUPL_ISCR_ORDR_OFF_ANNIV_IND
  FROM PI_RPSTRY_PLW_PROD.PLW_T.TRM_IFS_HS TIH
  JOIN MARTECH_V.VW__PLW_TRM PT
    ON PT.PLW_POL_SYSKEY = TIH.PLW_POL_SYSKEY
   AND PT.TRM_SQ_NBR = TIH.TRM_SQ_NBR
;