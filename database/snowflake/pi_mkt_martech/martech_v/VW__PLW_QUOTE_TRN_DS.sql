CREATE OR REPLACE VIEW MARTECH_V.VW__PLW_QUOTE_TRN_DS AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__PLW_QUOTE_TRN_DS
* PURPOSE: view Share for QUOTE TRANSACTION DS
* FLD ID : 21
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           N/A             Initial version
* 2024-01-23    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_PLW_QUOTE_TRN_DS TO VW__PLW_QUOTE_TRN_DS
*****************************************************************************************/
SELECT QTD.QUOTE_SYSKEY
     , QTD.QUOTE_SQ_NBR
     , QTD.QUOTE_DS_SQ_NBR
     , QTD.DS_CD
     , QTD.DS_LVL_CD
     , QTD.QUOTE_IE_SYSKEY
     , QTD.QUOTE_SPERS_SYSKEY
     , QTD.SPERS_ROLE_CD
     , QTD.QUOTE_DS_SRC_DT
     , QTD.QUOTE_DS_CH_EFF_DT
     , QTD.TRN_SRC_CD
     , QTD.PLW_PROC_CD
     , QTD.ERR_SQ_NBR
     , QTD.PLW_CYC_DT
     , QTD.DS_AMT
  FROM PI_RPSTRY_PLW_PROD.PLW_T.QUOTE_TRN_DS QTD
  JOIN MARTECH_V.VW__PLW_QUOTE_TRN QT
    ON QT.QUOTE_SYSKEY = QTD.QUOTE_SYSKEY
   AND QT.QUOTE_SQ_NBR = QTD.QUOTE_SQ_NBR
;