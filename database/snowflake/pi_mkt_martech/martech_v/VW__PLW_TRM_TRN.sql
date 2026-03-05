CREATE OR REPLACE VIEW MARTECH_V.VW__PLW_TRM_TRN AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__PLW_TRM_TRN
* PURPOSE: view Share for POLICY TERM TRANSACTION
* FLD ID : 26
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           N/A             Initial version
* 2023-07-12    N. Gaither        TRVES-559       Changed Updated Source View Name
* 2024-01-24    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_PLW_POLICY_TERM_TRN TO VW__PLW_TRM_TRN
*****************************************************************************************/
SELECT TT.PLW_POL_SYSKEY
     , TT.TRM_SQ_NBR
     , TT.TRM_TRN_SQ_NBR
     , TT.TRN_TM_STMP
     , TT.TRN_SRC_DT
     , TT.TRN_CH_EFF_DT
     , TT.TRN_SRC_CD
     , TT.PLW_PROC_CD
     , TT.ERR_SQ_NBR
     , TT.PLW_CYC_DT
     , TT.TRN_TYP
     , TT.SRC_MI_TRN_TYP
     , TT.TRN_NET_PRM_CH_AMT
     , TT.TRN_NET_TAX_CH_AMT
     , TT.POL_STS_CD
     , TT.TRN_ORIG_ID
     , TT.CURR_TRM_PRM_AMT
     , TT.TRN_PRO_RT_FCT
     , TT.TRN_UNUSE_CH_EFF_DT
     , TT.TRN_UNUSE_SRC_DT
     , TT.TRN_NET_PRM_COMM_CH_AMT
     , TT.TRN_NET_TAX_COMM_CH_AMT
     , TT.NIF_TRM_ESTB_TRN_TYP
     , TT.SESS_ID
     , TT.PROC_REQ_ID
     , TT.PROC_EVNT_ID
     , TT.USER_SEL_ACT_CD
     , TT.PROC_DT_WTHN_UNDW_WNDW_CD
     , TT.PROP_TERR_CD_CH_IND
     , TT.GRID_CD_CH_IND
     , TT.USER_ID
     , TT.USER_TYP_CD
     , TT.CONT_SQ_CD
     , TT.TRN_APPL_CD
     , TT.TRN_TRM_STS_CD
  FROM PI_RPSTRY_PLW_PROD.PLW_T.TRM_TRN TT
  JOIN MARTECH_V.VW__PLW_TRM PT
    ON PT.PLW_POL_SYSKEY = TT.PLW_POL_SYSKEY
   AND PT.TRM_SQ_NBR = TT.TRM_SQ_NBR
;