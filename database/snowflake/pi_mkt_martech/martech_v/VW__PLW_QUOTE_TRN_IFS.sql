CREATE OR REPLACE VIEW MARTECH_V.VW__PLW_QUOTE_TRN_IFS AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__PLW_QUOTE_TRN_IFS
* PURPOSE: view Share for QUOTE TRANSACTION IFS
* FLD ID : 20
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           N/A             Initial version
* 2024-01-23    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_PLW_QUOTE_TRN_IFS TO VW__PLW_QUOTE_TRN_IFS
*****************************************************************************************/
SELECT QTI.QUOTE_SYSKEY
     , QTI.QUOTE_SQ_NBR
     , QTI.QUOTE_SPERS_SYSKEY
     , QTI.SPERS_ROLE_CD
     , QTI.IFS_TYP_CD
     , QTI.TRM_IFS_SRC_DT
     , QTI.TRM_IFS_CH_EFF_DT
     , QTI.IFS_ORDR_DT
     , QTI.TRN_SRC_CD
     , QTI.PLW_PROC_CD
     , QTI.ERR_SQ_NBR
     , QTI.PLW_CYC_DT
     , QTI.IFS_VEND_MDL
     , QTI.IFS_VEND_CD
     , QTI.IFS
     , QTI.IFS_RSN1
     , QTI.IFS_RSN2
     , QTI.IFS_RSN3
     , QTI.IFS_RSN4
     , QTI.IFS_DISP
     , QTI.IFS_REJ_TAG
     , QTI.IFS_REF_NBR
     , QTI.IFS_RNG_LTR
     , QTI.IFS_FCT
     , QTI.IFS_NBP_LTR_CD
     , QTI.IFS_ALPH
     , QTI.INS_SCOR_MDL_CD
     , QTI.INS_SCOR_DERIV_SRC_CD
     , QTI.INS_SCOR_ACQN_MTHD_CD
     , QTI.INS_SCOR_MNL_ENT_USER_ID
     , QTI.ISCR_TIER_GRP_CD
     , QTI.SUPL_ISCR
     , QTI.SUPL_ISCR_RSN1
     , QTI.SUPL_ISCR_RSN2
     , QTI.SUPL_ISCR_RSN3
     , QTI.SUPL_ISCR_RSN4
     , QTI.SUPL_ISCR_ALPH
     , QTI.SUPL_ISCR_DERIV_SRC_CD
     , QTI.SUPL_ISCR_MDL_CD
     , QTI.SUPL_ISCR_VEND_CD
     , QTI.SUPL_ISCR_ORDR_TMSTMP
     , QTI.SUPL_ISCR_RCV_DT
     , QTI.SUPL_ISCR_NBP_LTR_CD
     , QTI.SUPL_ISCR_NBP_VEND_CD
     , QTI.SUPL_ISCR_RPT_TYP_CD
  FROM PI_RPSTRY_PLW_PROD.PLW_T.QUOTE_TRN_IFS QTI
  JOIN MARTECH_V.VW__PLW_QUOTE_TRN QT
    ON QT.QUOTE_SYSKEY = QTI.QUOTE_SYSKEY
   AND QT.QUOTE_SQ_NBR = QTI.QUOTE_SQ_NBR
;