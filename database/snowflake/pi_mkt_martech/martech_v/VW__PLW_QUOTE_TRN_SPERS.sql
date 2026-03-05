create or replace view PI_MKT_MARTECH_DISC.MARTECH_V.VW__PLW_QUOTE_TRN_SPERS(
	QUOTE_SYSKEY,
	QUOTE_SQ_NBR,
	QUOTE_SPERS_SYSKEY,
	SPERS_ROLE_CD,
	INDIV_KEY,
	MAIL_CR_ADDR_KEY,
	MAIL_CR_HOUSEHOLD_KEY,
	MAIL_PHONE_KEY,
	RES_CR_ADDR_KEY,
	RES_CR_HOUSEHOLD_KEY,
	RES_PHONE_KEY,
	MRPT_CR_ADDR_KEY,
	MRPT_CR_HOUSEHOLD_KEY,
	MRPT_PHONE_KEY,
	RRPT_CR_ADDR_KEY,
	RRPT_CR_HOUSEHOLD_KEY,
	RRPT_PHONE_KEY,
	TRM_SPERS_ESTB_DT,
	TRN_SRC_CD,
	PLW_PROC_CD,
	ERR_SQ_NBR,
	PLW_CYC_DT,
	SPERS_INIT_EFF_DT,
	SPERS_AGE,
	SPERS_MRTL_STS_CD,
	SPERS_NM_PRFX,
	SPERS_FST_NM,
	SPERS_MIDL_INIT,
	SPERS_LST_NM,
	SPERS_NM_SFX,
	SPERS_NM,
	SPERS_DT_OF_BTH,
	SPERS_DESC,
	SPERS_OCP_CD,
	SPERS_OCP_DESC,
	SPERS_FIN_RESP_IND,
	SPERS_FIN_RESP_DT,
	SPERS_FIN_RESP_NBR,
	SPERS_GDR,
	TRM_SPERS_SRC_DT,
	TRM_SPERS_CH_EFF_DT,
	SPERS_MIDL_NM,
	TRN_SRC_DT,
	FILE_ID,
	RECORD_ID,
	CREATE_PROCESS_LOG_ID,
	UPDATE_PROCESS_LOG_ID
) as
/****************************************************************************************
* VIEW: MARTECH_V.VW__PLW_QUOTE_TRN_SPERS
* PURPOSE: view Share for PERSON QUOTE TRANSACTION
* FLD ID : 33
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-05-11    N. GAITHER        TRVES-304       Initial version
* 2023-06-26    Y.TAWK            N/A             ADDED TRN_SRC_DT to the view
* 2023-12-13    A.WHITE           TRVES-490       Update view to read from physical table
*                                 TRVES-606       Rename view from  VW__SHR_PLW_SPERS_QUOTE_TRANS to VW__PLW_QUOTE_TRN_SPERS
*****************************************************************************************/
SELECT 
	 QTS.quote_syskey
	, QTS.quote_sq_nbr
	, QTS.quote_spers_syskey
	, QTS.spers_role_cd
	, QTS.indiv_key
	, QTS.mail_cr_addr_key
	, QTS.mail_cr_household_key
	, QTS.mail_phone_key
	, QTS.res_cr_addr_key
	, QTS.res_cr_household_key
	, QTS.res_phone_key
	, QTS.mrpt_cr_addr_key
	, QTS.mrpt_cr_household_key
	, QTS.mrpt_phone_key
	, QTS.rrpt_cr_addr_key
	, QTS.rrpt_cr_household_key
	, QTS.rrpt_phone_key
	, QTS.trm_spers_estb_dt
	, QTS.trn_src_cd
	, QTS.plw_proc_cd
	, QTS.err_sq_nbr
	, QTS.plw_cyc_dt
	, QTS.spers_init_eff_dt
	, QTS.spers_age
	, QTS.spers_mrtl_sts_cd
	, QTS.spers_nm_prfx
	, QTS.spers_fst_nm
	, QTS.spers_midl_init
	, QTS.spers_lst_nm
	, QTS.spers_nm_sfx
	, QTS.spers_nm
	, QTS.spers_dt_of_bth
	, QTS.spers_desc
	, QTS.spers_ocp_cd
	, QTS.spers_ocp_desc
	, QTS.spers_fin_resp_ind
	, QTS.spers_fin_resp_dt
	, QTS.spers_fin_resp_nbr
	, QTS.spers_gdr
	, QTS.trm_spers_src_dt
	, QTS.trm_spers_ch_eff_dt
	, QTS.spers_midl_nm
	, QTS.trn_src_dt
	, QTS.file_id
	, QTS.record_id
	, QTS.create_process_log_id
	, QTS.update_process_log_id
  FROM MARTECH_T.PLW_QUOTE_TRN_SPERS QTS
;