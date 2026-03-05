CREATE OR REPLACE VIEW MARTECH_LOAD.VW__INPUT_QQ_HISTORIC AS 
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__INPUT_QQ_HISTORIC
* PURPOSE: INPUT VIEW FOR QQ_HISTORIC
* FLD ID : 16
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-05-01    N. GAITHER        N/A             INITIAL VERSION
* 2023-05-15    Y. TAWK           TRVES-399       ADDED HASHED_VALUE
* 2023-06-06    N. GAITHER        TRVES-414       REMOVED NON-CR RELATED COLUMNS
*****************************************************************************************/
SELECT 
--Web Quote Tran
  wqt.web_quote_sess_id
  , wqt.webq_trn_src_dt
  , indv.iid fmr_iid
  , indv.indv_nm_prfx
  , indv.indv_fst_nm
  , indv.indv_midl_nm
  , indv.indv_lst_nm
  , indv.indv_nm_sfx
  , indv.indv_nm
  , indv.indv_dt_of_bth
--address
  , adr.aid fmr_aid
  , INDV_ADR.INDV_ADR_TYP_CD
  , adr.adr_ln1
  , adr.adr_ln2
  , adr.adr_ln3
  , adr.cty_nm
  , adr.st_cd
  , adr.zip_cd5
,CASE
    WHEN indv_adr.FMR_SRC_SUB_CD = 'QQPO' THEN 1 
    WHEN indv_adr.FMR_SRC_SUB_CD = 'QQDR' THEN 2 
    WHEN indv_adr.FMR_SRC_SUB_CD = 'QQPL' THEN 3
    WHEN indv_adr.FMR_SRC_SUB_CD = 'QPII' THEN 4
    WHEN indv_adr.FMR_SRC_SUB_CD = 'IPII' THEN 5
    WHEN indv_adr.FMR_SRC_SUB_CD = 'CRCC' THEN 6 
    WHEN indv_adr.FMR_SRC_SUB_CD = 'CCFP' THEN 7 
    WHEN indv_adr.FMR_SRC_SUB_CD = 'CRPP' THEN 8
    WHEN indv_adr.FMR_SRC_SUB_CD = 'CRPC' THEN 9
    WHEN indv_adr.FMR_SRC_SUB_CD = 'CRDL' THEN 10
    WHEN indv_adr.FMR_SRC_SUB_CD = 'GENV' THEN 11
    ELSE 12 
    END AS fmr_adr_src_rank
  , ABS((wqt.fmr_cyc_dt - indv_adr.fmr_cyc_dt)) AS adr_num_days 
--Email
  , email.email_adr
  , CASE 
    WHEN indv_email.FMR_SRC_SUB_CD = 'QQPO' THEN 1 
    WHEN indv_email.FMR_SRC_SUB_CD = 'QQDR' THEN 2 
    WHEN indv_email.FMR_SRC_SUB_CD = 'QQPL' THEN 3
   WHEN indv_email.FMR_SRC_SUB_CD = 'QPII' THEN 4
    WHEN indv_email.FMR_SRC_SUB_CD = 'IPII' THEN 5
    WHEN indv_email.FMR_SRC_SUB_CD = 'CRCC' THEN 6 
    WHEN indv_email.FMR_SRC_SUB_CD = 'CCFP' THEN 7 
    WHEN indv_email.FMR_SRC_SUB_CD = 'CRPP' THEN 8
    WHEN indv_email.FMR_SRC_SUB_CD = 'CRPC' THEN 9
    WHEN indv_email.FMR_SRC_SUB_CD = 'CRDL' THEN 10
    WHEN indv_email.FMR_SRC_SUB_CD = 'GENV' THEN 11
    ELSE 12
    END AS fmr_em_src_rank 
  , ABS((wqt.fmr_cyc_dt - indv_email.fmr_cyc_dt)) AS em_num_days
  , SHA2(NVL(indv.INDV_FST_NM,'') || '^' || NVL(indv.INDV_MIDL_NM ,'') || '^' || NVL(indv.INDV_LST_NM ,'') || '^' || NVL(indv.INDV_NM_SFX ,'') || '^' || NVL(indv.INDV_NM ,'') 
                 || '^' || NVL(adr.ADR_LN1 ,'') || '^' || NVL(adr.CTY_NM ,'') || '^' || NVL(adr.ST_CD ,'') || '^' || NVL(adr.ZIP_CD5 ,'')
                 || '^' || NVL(email.EMAIL_ADR ,'')) AS HASHED_VALUE
FROM pi_rpstry_fmr_prod.fmr_t.webquote_trn  wqt
INNER JOIN pi_rpstry_fmr_prod.fmr_t.indv  indv
        ON pri_nm_insd_iid = indv.iid
LEFT OUTER JOIN pi_rpstry_fmr_prod.fmr_t.indv_adr indv_adr
        ON pri_nm_insd_iid  = indv_adr.iid
       AND wqt.fmr_cyc_dt <= indv_adr.fmr_updt_cyc_dt
LEFT OUTER JOIN pi_rpstry_fmr_prod.fmr_t.adr adr
        ON indv_adr.aid = adr.aid
LEFT OUTER JOIN pi_rpstry_fmr_prod.fmr_t.indv_email indv_email
        ON pri_nm_insd_iid  = indv_email.iid
        AND wqt.fmr_cyc_dt <= indv_email.fmr_updt_cyc_dt
LEFT OUTER JOIN pi_rpstry_fmr_prod.fmr_t.email email
        ON indv_email.email_id = email.email_id
WHERE TO_DATE(webq_trn_src_dt) >= '2015-01-01'
  AND TO_DATE(webq_trn_src_dt)  < '2022-11-01'
  AND pri_nm_insd_iid > 0
  AND TRIM(UPPER(INDV_ADR.INDV_ADR_TYP_CD)) IN ('M','R')
QUALIFY ROW_NUMBER () OVER (PARTITION BY INDV.IID, WQT.WEBQ_TRN_SRC_DT, CASE WHEN INDV_ADR.INDV_ADR_TYP_CD IS NOT NULL THEN INDV_ADR.INDV_ADR_TYP_CD ELSE 'ZZZZZZ' END
                                ORDER BY CASE WHEN INDV_ADR.INDV_ADR_TYP_CD IS NOT NULL THEN ADR_NUM_DAYS ELSE 9999 END
                                       , CASE WHEN INDV_ADR.INDV_ADR_TYP_CD IS NOT NULL THEN PRI_ADR_IND ELSE 'ZZZZZZ' END DESC
                                       , CASE WHEN INDV_ADR.INDV_ADR_TYP_CD IS NOT NULL THEN FMR_ADR_SRC_RANK ELSE 9999 END
                                       , CASE WHEN INDV_EMAIL.EMAIL_ID IS NOT NULL THEN EM_NUM_DAYS ELSE 9999 END
                                       , CASE WHEN INDV_EMAIL.EMAIL_ID IS NOT NULL THEN PRI_EMAIL_IND ELSE 'ZZZZZZ' END DESC
                                       , CASE WHEN INDV_EMAIL.EMAIL_ID IS NOT NULL THEN FMR_EM_SRC_RANK ELSE 9999 END) = 1
;