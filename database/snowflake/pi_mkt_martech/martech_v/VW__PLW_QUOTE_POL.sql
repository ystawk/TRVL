CREATE OR REPLACE VIEW MARTECH_V.VW__PLW_QUOTE_POL AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__PLW_QUOTE_POL
* PURPOSE: view Share for QUOTE POLICY
* FLD ID : 17
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           N/A             Initial version
* 2024-02-05    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_PLW_QUOTE_POLICY TO VW__PLW_QUOTE_POL
*****************************************************************************************/
SELECT QUOTE_SYSKEY
     , PLW_POL_SYSKEY
     , POL_ACCT_NBR
     , POL_FM
     , SRC_POL_SQ_NBR
     , ESTB_SRC_CD
     , TRN_SRC_CD
     , PLW_PROC_CD
     , ERR_SQ_NBR
     , PLW_CYC_DT
     , CURR_RPT_OFC_NBR
     , CURR_SRVC_OFC_NBR
     , POL_ORIG_EFF_DT
     , POL_ORIG_SRC_DT
     , SRC_OF_BUS
     , BUS_LOST_RSN_CD
     , PRE_TAP_CO_CD
     , PRR_POL_NBR
     , MKT_PRTN_POL_NBR
     , SRC_CUST_ID
     , INIT_CNSLR_ID
     , INIT_ORIG_ID
     , NBR_AIP_MO
     , ORIG_AIP_EFF_DT
     , NBR_CLM_PRR_CO
     , CROS_SOLD_CD
     , PRR_INS_LMT_CD
     , PRR_INS_LMT_AMT
     , PRR_INS_DAY_LPSE
     , PRR_CO_CD
     , PRR_CO_POL_NBR
     , PRR_CO_PRD_CD
     , PRR_CO_EFF_DT
     , PRR_CO_ORIG_EFF_DT
     , PRR_CO_CUST_ID
     , PRR_CO_TRM_PRM_AMT
     , PRR_CO_ACT_CD
     , PRR_CO_TRM_LEN_MO
     , NEW_BUS_RSN_CD
     , NEW_BUS_QUOTE_NBR
     , ORIG_QUOTE_DT
     , PIWPLIP_POL_SYSKEY
     , PRR_PLW_POL_SYSKEY
     , PLIP_POL_SQ_NBR
     , NBR_DAYS_QUOTE_EFF
     , ORIG_BI_LMT1_AMT
     , ORIG_BI_LMT_PERS_AMT
     , PRR_INS_DAY_LPSE_CD
     , PRR_EXP_DT
     , PRR_POL_PLN
     , PRR_SRC_OF_BUS
     , PRR_WRT_CO
     , PW_CONTR_NBR
     , PW_MSTR_CONTR_NBR
     , PW_POL_CONV_RUN_DT
     , PW_POL_CONV_SCAN_DT
     , PW_POL_CONV_STS
     , PW_POL_CONV_VLD_DT
     , PW_POL_NBR
     , PW_VER_NBR
     , REW_RSN_DESC
     , CURR_NI_QUOTE_SPERS_SYSKEY
     , CURR_QUOTE_STS_CD
     , CURR_INS_CARR_NM
     , CURR_PLW_PRDCT_CD
     , CURR_PLW_PRDCT_SBTYP_CD
     , ESTB_CTL_ST_CD
     , CURR_POL_PRD_CD
     , CURR_MKT_TYP
     , CURR_MKT_SBTYP
     , POL_PLN
     , QUOTE_ISS_IND
     , PRDCT_LN_CD
     , LST_QUOTE_DT
     , VMT_PRTCP_IND
     , VMT_ALL_VH_ENRL_IND
     , PRCR_AM_BEST_CO_NBR
     , PRCR_CONT_INSD_MO
     , POL_ORIG_APPL_CD
     , ORIG_BI_LMT_AMT_GRP
     , PRCR_CONT_INSD_NBR_YR_CD
     , NEW_TO_TRAV_IND
     , SPCL_COMM_TYP_CD
     , CO_OVRIDE_USER_ID
     , ORIG_IHR_RPT_ADMIT_COMPAR_CD
     , INIT_NB_POL_EFF_DT
     , INIT_NB_POL_EFF_DT_OVRIDE_IND
     , POL_SPNOFF_TYP_CD
     , FST_QUOTE_TRN_DT
     , CONDO_COOP_IND
     , AM_BEST_PAR_CO_NBR
     , AM_BEST_PAR_CO_NM
     , IHR_PRSUT_APPL_IND
  FROM PI_RPSTRY_PLW_PROD.PLW_T.QUOTE_POL
 WHERE PLW_CYC_DT >= '2015-01-01'
;