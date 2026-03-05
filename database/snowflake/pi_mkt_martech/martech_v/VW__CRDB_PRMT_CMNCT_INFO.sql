CREATE OR REPLACE VIEW MARTECH_V.VW__CRDB_PRMT_CMNCT_INFO AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__CRDB_PRMT_CMNCT_INFO
* PURPOSE: VIEW SHARE FOR CRDB.
* FLD ID : 
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-07-12    Y. TAWK           TRVES-515       INITIAL VERSION
* 2023-08-04    N. GAITHER        TRVES-601       ADDING NAME COLUMNS TO CONSUMPTION VIEW
* 2023-12-21    Y. TAWK           TRVES-653       ADD CMPGN_DIM_KEY
*                                 TRVES-606       RENAME VIEW VW__CRDB TO VW__CRDB_PRMT_CMNCT_INFO
*****************************************************************************************/
SELECT CRDB.CRDB_ID
     , CRDB.INDIV_KEY
     , CRDB.SPERS_FST_NM
     , CRDB.SPERS_MIDL_NM
     , CRDB.SPERS_LST_NM
     , CRDB.SPERS_NM_SFX
     , CRDB.DIR_MKT_ACCT_CD
     , CRDB.VEND_CMPGN_ID
     , CRDB.FLGT_NBR
     , CRDB.MAIL_ADVT_CREAT_CD
     , CRDB.MEDM_CD
     , CRDB.PRMT_TYP_CD
     , CRDB.SBU_CD
     , CRDB.CR_ADDR_KEY
     , CRDB.CR_HOUSEHOLD_KEY
     , CRDB.CMPGN_PRD_CD
     , CRDB.MAIL_TMSTMP
     , CRDB.EXTR_CUST_ID
     , CRDB.SLCT_LIST_SRC_CD
     , CRDB.MAIL_VEND_SRC_DT
     , CRDB.DIR_MKT_AUTO_ISCR_MDL_CD
     , CRDB.DIR_MKT_PROP_ISCR_MDL_CD
     , CRDB.MAIL_ADVT_CREAT_TST_CD
     , CRDB.PROS_ID
     , CRDB.PROS_MTCH_IND
     , CRDB.CYC_DT
     , CRDB.CMPGN_DIM_KEY
     , CRDB.FILE_ID
     , CRDB.RECORD_ID
     , CRDB.CREATE_PROCESS_LOG_ID
     , CRDB.UPDATE_PROCESS_LOG_ID
  FROM MARTECH_T.CRDB CRDB
;