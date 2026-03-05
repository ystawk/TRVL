create or replace view MARTECH_LOAD.VW__STG_INDIV_ADDR as
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__STG_INDIV_ADDR
* PURPOSE: VIEW TO LOAD INDV_ADDR TABLE
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER      JIRA         DESCRIPTION
* ----          ---------      ----         -----------
* 2023-04-27    N. GAITHER     N/A          INITIAL VERSION
* 2023-05-05    N. GAITHER     N/A          ADDED ADDR_TYPE_CODE
* 2023-05-16    N. GAITHER     TRVES-388    ADDED COA_IND AND US_NCOA FIELDS
* 2023-06-13    N. GAITHER     TRVES-441    ADDED RE-ENTRY TO DEDUPED ADDRESSES ON HASHED_VALUE 
* 2023-06-22    N. GAITHER     TRVES-447    ADDED DMA_PANDER_IND
*****************************************************************************************/
SELECT
c.cr_indiv_key
,c.cr_addr_key
,adt.addr_type_code
,c.cr_cdi_created_record_flag as coa_ind
,c.ncoa_move_type as us_ncoa_move_type
,c.ncoa_move_code as us_ncoa_move_cd
,c.ncoa_movein_date as us_ncoa_move_date
,c.dma_mail_flag as dma_pander_ind
,c.file_id
,c.record_id
FROM MARTECH_LOAD.VW_PARTY_CR_BATCH c
LEFT JOIN MARTECH_LOAD.PARTY_CR_DEDUP_XREF x
ON c.PASSTHROUGH = x.HASHED_VALUE
LEFT JOIN MARTECH_T.ADDR_TYPE adt
ON adt.ADDR_TYPE_DESC = COALESCE (x.INPUT_USER_1, c.INPUT_USER_1)
WHERE c.cr_indiv_key IS NOT NULL
AND c.cr_addr_key IS NOT NULL;