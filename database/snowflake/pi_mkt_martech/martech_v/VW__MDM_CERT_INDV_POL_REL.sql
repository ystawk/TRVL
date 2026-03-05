CREATE OR REPLACE VIEW MARTECH_V.VW__MDM_CERT_INDV_POL_REL AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__MDM_CERT_INDV_POL_REL
* PURPOSE: view Share for MDM POLICY REL
* FLD ID : 6
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           N/A             Initial version
* 2024-01-24    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_MDM_INDV_POL_REL TO VW__MDM_CERT_INDV_POL_REL
*****************************************************************************************/
SELECT MDM_PERS_ID
     , POL_REL_ROLE_CD
     , POL_ACCT_NBR
     , POL_FM
     , SRC_POL_SQ_NBR
     , TRM_EFF_DT
     , TRM_EXP_DT
     , ROW_STRT_TMSTMP
     , ROW_END_TMSTMP
     , CDC_CD
     , INDV_POL_REL_EFF_DT
     , INDV_POL_REL_EXP_DT
     , POL_PRD_CD
  FROM PI_EVNT_INDEVNT_PROD.INDEVNT_T.CERT_INDV_POL_REL
;