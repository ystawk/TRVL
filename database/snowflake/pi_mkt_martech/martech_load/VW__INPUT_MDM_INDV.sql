CREATE OR REPLACE VIEW MARTECH_LOAD.VW__INPUT_MDM_INDV AS 
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__INPUT_MDM_INDV
* PURPOSE: INPUT VIEW FOR MDM_INDV
* FLD ID : 5
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-10    N. GAITHER        N/A             INITIAL VERSION
* 2023-05-15    N. GAITHER        TRVES-399       ADDED MAIL AND RES HASHED VALUES
* 2023-06-06    N. GAITHER        TRVES-415       ADDED DEDUPING LOGIC AND REMOVED UNECCESSARY
*                                                 COLUMNS RELATED TO TRVES-414
* 2023-12-20    Y. TAWK           TRVES-641       ADD COLUMN LOAD_TMSTMP
*****************************************************************************************/
SELECT MDM_PERS_ID
     , ROW_STRT_TMSTMP
     , ROW_END_TMSTMP
     , CDC_CD
     , INDV_FULL_NM
     , INDV_FST_NM
     , INDV_LST_NM
     , INDV_NM_SFX
     , INDV_NM_PRFX
     , INDV_MI
     , BTH_DT
     , RES_ADR_LN
     , RES_ADR_CITY
     , RES_ADR_ST_CD
     , RES_ADR_PST_5_CD
     , RES_TEL_NBR
     , MAIL_ADR_LN
     , MAIL_ADR_CITY
     , MAIL_ADR_ST_CD
     , MAIL_ADR_PST_5_CD
     , MAIL_TEL_NBR
     , CELL_TEL_NBR
     , EMAIL_ADR
     , SHA2(NVL(TRIM(TBL.INDV_FST_NM),'') || '^' || NVL(TRIM(TBL.INDV_MI) ,'') || '^' || NVL(TRIM(TBL.INDV_LST_NM) ,'') || '^' || NVL(TRIM(TBL.INDV_NM_SFX) ,'') || '^' || NVL(TRIM(TBL.INDV_FULL_NM) ,'')
          || '^' || NVL(TRIM(TBL.MAIL_ADR_LN) ,'') || '^' || NVL(TRIM(TBL.MAIL_ADR_CITY) ,'') || '^' || NVL(TRIM(TBL.MAIL_ADR_ST_CD) ,'') || '^' || NVL(TRIM(TBL.MAIL_ADR_PST_5_CD) ,'')
          || '^' || NVL(TRIM(TBL.EMAIL_ADR) ,'')) AS HASHED_VALUE_MAIL
     , SHA2(NVL(TRIM(TBL.INDV_FST_NM),'') || '^' || NVL(TRIM(TBL.INDV_MI) ,'') || '^' || NVL(TRIM(TBL.INDV_LST_NM) ,'') || '^' || NVL(TRIM(TBL.INDV_NM_SFX) ,'') || '^' || NVL(TRIM(TBL.INDV_FULL_NM) ,'')
          || '^' || NVL(TRIM(TBL.RES_ADR_LN) ,'') || '^' || NVL(TRIM(TBL.RES_ADR_CITY) ,'') || '^' || NVL(TRIM(TBL.RES_ADR_ST_CD) ,'') || '^' || NVL(TRIM(TBL.RES_ADR_PST_5_CD) ,'')
          || '^' || NVL(TRIM(TBL.EMAIL_ADR) ,'')) AS HASHED_VALUE_RES
     , LOAD_TMSTMP
  FROM PI_EVNT_INDEVNT_PROD.INDEVNT_T.CERT_INDV TBL
QUALIFY ROW_NUMBER() OVER (PARTITION BY MDM_PERS_ID, ROW_STRT_TMSTMP, ROW_END_TMSTMP 
                               ORDER BY CASE WHEN UPPER(TRIM(CDC_CD)) = 'D' THEN 1 WHEN UPPER(TRIM(CDC_CD)) = 'U' THEN 2 WHEN UPPER(TRIM(CDC_CD)) = 'I' THEN 3 ELSE 4 END
                                      , LEN(NVL(INDV_FULL_NM, '')) DESC
                                      , LEN(NVL(INDV_FST_NM, '')) DESC
                                      , LEN(NVL(INDV_LST_NM, '')) DESC
                                      , LEN(NVL(INDV_NM_SFX, '')) DESC
                                      , LEN(NVL(INDV_NM_PRFX, '')) DESC
                                      , BTH_DT DESC
                                      , GNDR_CD DESC
                                      , MRTL_STS_CD DESC
                                      , CUST_SNC_DT DESC
                                      , LEN(NVL(RES_ADR_LN, '')) DESC
                                      , LEN(NVL(RES_ADR_CITY, '')) DESC
                                      , LEN(NVL(RES_ADR_ST_CD, '')) DESC
                                      , RES_TEL_NBR DESC
                                      , LEN(NVL(MAIL_ADR_LN, '')) DESC
                                      , LEN(NVL(MAIL_ADR_CITY, '')) DESC
                                      , LEN(NVL(MAIL_ADR_ST_CD, '')) DESC
                                      , MAIL_TEL_NBR DESC
                                      , CELL_TEL_NBR DESC
                                      , LEN(NVL(EMAIL_ADR, '')) DESC
                          ) = 1
;