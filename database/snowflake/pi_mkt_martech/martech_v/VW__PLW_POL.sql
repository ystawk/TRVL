  CREATE OR REPLACE VIEW MARTECH_V.VW__PLW_POL AS
  /****************************************************************************************
  * VIEW: MARTECH_V.VW__PLW_POL
  * PURPOSE: view Share for POLICY
  * FLD ID : 22
  * Change Log:
  * Date          Developer         Jira            Description
  * ----          ---------         ----            -----------
  * 2023-04-03    Y. Tawk           N/A             Initial version
  * 2024-01-24    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_PLW_POLICY TO VW__PLW_POL
  * 2024-02-06    Y. Tawk           TRVES-694       Update query to remove duplication
  *****************************************************************************************/
  SELECT P.PLW_POL_SYSKEY
       , P.POL_ACCT_NBR
       , P.POL_FM
       , P.SRC_POL_SQ_NBR
       , P.ESTB_SRC_CD
       , P.ESTB_CTL_ST_CD
       , P.TRN_SRC_CD
       , P.PLW_PROC_CD
       , P.ERR_SQ_NBR
       , P.PLW_CYC_DT
       , P.CURR_POL_PRD_CD
       , P.CURR_RPT_OFC_NBR
       , P.CURR_SRVC_OFC_NBR
       , P.POL_ORIG_EFF_DT
       , P.POL_ORIG_SRC_DT
       , P.SRC_OF_BUS
       , P.BUS_LOST_RSN_CD
       , P.PRE_TAP_CO_CD
       , P.PRR_POL_NBR
       , P.MKT_PRTN_POL_NBR
       , P.SRC_CUST_ID
       , P.INIT_CNSLR_ID
       , P.INIT_ORIG_ID
       , P.NBR_AIP_MO
       , P.ORIG_AIP_EFF_DT
       , P.NBR_CLM_PRR_CO
       , P.CROS_SOLD_CD
       , P.PRR_INS_LMT_CD
       , P.PRR_INS_LMT_AMT
       , P.PRR_INS_DAY_LPSE
       , P.PRR_CO_CD
       , P.PRR_CO_POL_NBR
       , P.PRR_CO_PRD_CD
       , P.PRR_CO_EFF_DT
       , P.PRR_CO_ORIG_EFF_DT
       , P.PRR_CO_CUST_ID
       , P.PRR_CO_TRM_PRM_AMT
       , P.PRR_CO_ACT_CD
       , P.PRR_CO_TRM_LEN_MO
       , P.NEW_BUS_RSN_CD
       , P.NEW_BUS_QUOTE_NBR
       , P.ORIG_QUOTE_DT
       , P.PIWPLIP_POL_SYSKEY
       , P.PRR_PLW_POL_SYSKEY
       , P.PLIP_POL_SQ_NBR
       , P.NBR_DAYS_QUOTE_EFF
       , P.ORIG_BI_LMT1_AMT
       , P.ORIG_BI_LMT_PERS_AMT
       , P.PRR_INS_DAY_LPSE_CD
       , P.REW_RSN_DESC
       , P.PRR_WRT_CO
       , P.PRR_SRC_OF_BUS
       , P.PRR_POL_PLN
       , P.PRR_EXP_DT
       , P.PW_POL_CONV_SCAN_DT
       , P.PW_POL_CONV_RUN_DT
       , P.PW_POL_CONV_VLD_DT
       , P.PW_POL_CONV_STS
       , P.PW_POL_NBR
       , P.PW_CONTR_NBR
       , P.PW_MSTR_CONTR_NBR
       , P.PW_VER_NBR
       , P.CURR_NON_FAC_MKT_TYP
       , P.CURR_NON_FAC_MKT_SBTYP
       , P.PRDCT_LN_CD
       , P.CURR_FAC_MKT_TYP
       , P.CURR_FAC_MKT_SBTYP
       , P.PRCR_AM_BEST_CO_NBR
       , P.PRCR_CONT_INSD_MO
       , P.PRR_ISCR
       , P.BK_TRNSF_CD
       , P.RQR_DWN_PAY_IND
       , P.RQR_DWN_PAY_AMT
       , P.RQR_DWN_PAY_PCT
       , P.POL_ORIG_APPL_CD
       , P.QUOTE_PRTN_NM
       , P.INTD_DWN_PAY_AMT
       , P.INTD_DWN_PAY_PCT
       , P.SRC_OF_BUS_NM
       , P.CANC_DECL_NON_REN_IND
       , P.AFF_IND
       , P.POL_ORIG_RT_DT
       , P.SRC_POL_ID
       , P.ORIG_POL_PGM_EFF_DT
       , P.PRCR_CONT_INSD_NBR_YR_CD
       , P.POL_PLN_CONV_CD
       , P.NEW_TO_TRAV_IND
       , P.SPCL_COMM_TYP_CD
       , P.CO_OVRIDE_USER_ID
       , P.IHR_RPT_ADMIT_COMPAR_CD
       , P.ORIG_QUOTE_DT_OVRIDE_IND
       , P.NB_REN_CONV_PREFL_IND
       , P.PREFL_TYP_CD
       , P.SUPL_ISCR_ORIG_ORDR_DT
       , P.INIT_NB_POL_EFF_DT
       , P.INIT_NB_POL_EFF_DT_OVRIDE_IND
       , P.POL_SPNOFF_TYP_CD
       , P.DWN_PAY_MDL_OTCOME_DTL_CD
       , P.DWN_PAY_MDL_RSLT_CD
       , P.POL_CONV_MTHD_CD
       , P.CONDO_COOP_IND
       , P.NOLS_AFFRM_IND
       , P.ORIG_SRC_POL_PRD_CD
       , P.AM_BEST_PAR_CO_NBR
       , P.AM_BEST_PAR_CO_NM
       , P.IHR_PRSUT_APPL_IND
    FROM PI_RPSTRY_PLW_PROD.PLW_T.POL P
   WHERE EXISTS (SELECT 1 
                   FROM MARTECH_V.VW__PLW_TRM PT
                  WHERE PT.PLW_POL_SYSKEY = P.PLW_POL_SYSKEY)
  ;