CREATE OR REPLACE VIEW MARTECH_V.VW__PLW_TRM_DS_HS AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__PLW_TRM_DS_HS
* PURPOSE: view Share for POLICY TERM DS HISTORY
* FLD ID : 29
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           N/A             Initial version
* 2023-07-12    N. Gaither        TRVES-559       Changed Updated Source View Name
* 2024-01-24    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_PLW_POLICY_TERM_DS_HIST TO VW__PLW_TRM_DS_HS
*****************************************************************************************/
SELECT TDH.PLW_POL_SYSKEY
     , TDH.TRM_SQ_NBR
     , TDH.TRM_DS_SQ_NBR
     , TDH.TRM_DS_HS_SQ_NBR
     , TDH.DS_CD
     , TDH.DS_LVL_CD
     , TDH.IE_SYSKEY
     , TDH.TOIE_SQ_NBR
     , TDH.SPERS_SYSKEY
     , TDH.SPERS_ROLE_CD
     , TDH.TRM_DS_SRC_DT
     , TDH.TRM_DS_CH_EFF_DT
     , TDH.TRN_SRC_CD
     , TDH.PLW_PROC_CD
     , TDH.ERR_SQ_NBR
     , TDH.PLW_CYC_DT
     , TDH.ROW_OFS_SRC_DT
     , TDH.ROW_OFS_EFF_DT
     , TDH.ROW_OFS_CYC_DT
     , TDH.OFS_PROC_CD
     , TDH.TRM_HS_SQ_NBR
     , TDH.TIE_HS_SQ_NBR
     , TDH.TOIE_HS_SQ_NBR
     , TDH.TRM_SPERS_HS_SQ_NBR
     , TDH.DS_AMT
  FROM PI_RPSTRY_PLW_PROD.PLW_T.TRM_DS_HS TDH
  JOIN MARTECH_V.VW__PLW_TRM PT
    ON PT.PLW_POL_SYSKEY = TDH.PLW_POL_SYSKEY
   AND PT.TRM_SQ_NBR = TDH.TRM_SQ_NBR
;