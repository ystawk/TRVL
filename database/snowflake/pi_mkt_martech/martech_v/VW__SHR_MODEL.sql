CREATE OR REPLACE VIEW MARTECH_V.VW__SHR_MODEL AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__SHR_MODEL
* PURPOSE: view Share for MODEL
* FLD ID : 7
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           N/A             Initial version
*****************************************************************************************/
SELECT PLW_POL_SYSKEY
     , PLE_PREDCT_DT
     , QUOTE_SYSKEY
     , PLE_YR_CNT
     , EXPT_LFTM_TRM_PRM_AMT
     , PLE_MDL_VER_NM
     , PLE_POL_ATR_DT
     , ROW_CREAT_TS
  FROM PI_POLANLY_PLE_PROD.PLE_T.PLE_MDL_INFO
;