CREATE OR REPLACE VIEW MARTECH_V.VW__WILEN_MAIL_PRMT_DLVR_INFO AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__WILEN_MAIL_PRMT_DLVR_INFO
* PURPOSE: view Share for Wilen Delivery
* FLD ID : 3
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           N/A             Initial version
* 2024-02-16    Y. Tawk           TRVES-606       RENAME VIEW VW__SHR_WILEN_DLVR TO VW__WILEN_MAIL_PRMT_DLVR_INFO
*****************************************************************************************/
SELECT SRC_CUST_ID
     , INTLGNT_MAIL_BARCD_SRL_NBR
     , MAIL_DLVR_TMSTMP
     , SRC_SYS_JOB_NBR
     , ROW_CREAT_TS
     , MAIL_FST_SCAN_TMSTMP
  FROM PI_MKT_ATTRIB_PROD.ATTRIB_T.MAIL_PRMT_DLVR_INFO
;