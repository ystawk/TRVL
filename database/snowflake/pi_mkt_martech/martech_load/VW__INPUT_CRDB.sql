CREATE OR REPLACE VIEW MARTECH_LOAD.VW__INPUT_CRDB AS 
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__INPUT_CRDB
* PURPOSE: INPUT VIEW FOR CRDB
* FLD ID : 4
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-10    N. GAITHER        N/A             INITIAL VERSION
* 2023-05-02    N. GAITHER        N/A             CHANGED SOURCE SCHEMA
* 2023-05-03    N. GAITHER        N/A             ADDED HASH VALUE
*****************************************************************************************/
SELECT SPERS_FST_NM
     , SPERS_MIDL_NM
     , SPERS_LST_NM
     , SPERS_NM_SFX
     , DIR_MKT_ACCT_CD
     , VEND_CMPGN_ID
     , FLGT_NBR
     , MAIL_ADVT_CREAT_CD
     , MEDM_CD
     , PRMT_TYP_CD
     , SBU_CD
     , SPERS_STR_ADR
     , SPERS_CTY
     , SPERS_ST_CD
     , SPERS_ZIP_CD
     , CMPGN_PRD_CD
     , MAIL_TMSTMP
     , EXTR_CUST_ID
     , SLCT_LIST_SRC_CD
     , MAIL_VEND_SRC_DT
     , DIR_MKT_AUTO_ISCR_MDL_CD
     , DIR_MKT_PROP_ISCR_MDL_CD
     , MAIL_ADVT_CREAT_TST_CD
     , PROS_ID
     , PROS_MTCH_IND
     , CYC_DT
     , SHA2(NVL(TRIM (SPERS_FST_NM),'') || '^' || NVL(TRIM (SPERS_MIDL_NM),'') || '^' || NVL(TRIM (SPERS_LST_NM),'') || '^' || NVL(TRIM (SPERS_NM_SFX),'')
         || '^' || NVL(TRIM (SPERS_STR_ADR),'') || '^' || NVL(TRIM (SPERS_CTY),'') || '^' || NVL(TRIM (SPERS_ST_CD),'') || '^' || NVL(TRIM (SPERS_ZIP_CD),'')) HASHED_VALUE
  FROM PI_MKT_ATTRIB_PROD.ATTRIB_T.PRMT_CMNCT_INFO
;