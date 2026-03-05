CREATE OR REPLACE VIEW MARTECH_V.VW__SHR_MDM_INDV AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__SHR_MDM_INDV
* PURPOSE: VIEW SHARE FOR MDM_INDV. Add Non-PII attributes from shared db
* FLD ID : 
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-07-06    Y. TAWK           TRVES-516       INITIAL VERSION
* 2023-08-07    N. GAITHER        TRVES-603       ADDING FILE_ID, RECORD_ID, ETC. 
*                                                 REMOVING COLUMNS NO LONGER NEEDED
*****************************************************************************************/
SELECT I.MDM_PERS_ID
     , I.ROW_STRT_TMSTMP
     , I.ROW_END_TMSTMP
     , I.INDIV_KEY
     , CI.INDV_FULL_NM
     , CI.INDV_FST_NM
     , CI.INDV_LST_NM
     , CI.INDV_NM_SFX
     , CI.INDV_NM_PRFX
     , CI.INDV_MI
     , CI.BTH_DT
     , CI.GNDR_CD
     , CI.MRTL_STS_CD
     , CI.CUST_SNC_DT
     , I.MAIL_CR_ADDR_KEY
     , I.MAIL_CR_HOUSEHOLD_KEY
     , I.RES_CR_ADDR_KEY
     , I.RES_CR_HOUSEHOLD_KEY 
     , I.EMAIL_KEY
     , I.MAIL_PHONE_KEY
     , I.RES_PHONE_KEY
     , I.CELL_PHONE_KEY
     , CI.CDC_CD
     , I.FILE_ID
     , I.RECORD_ID
     , I.CREATE_PROCESS_LOG_ID
     , I.UPDATE_PROCESS_LOG_ID
  FROM MARTECH_T.MDM_INDV I
  JOIN PI_EVNT_INDEVNT_PROD.INDEVNT_T.CERT_INDV CI
    ON I.MDM_PERS_ID = CI.MDM_PERS_ID 
   AND I.ROW_STRT_TMSTMP = CI.ROW_STRT_TMSTMP
   AND I.ROW_END_TMSTMP = CI.ROW_END_TMSTMP 
;