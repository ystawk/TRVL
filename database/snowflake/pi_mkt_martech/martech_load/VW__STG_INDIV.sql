create or replace view MARTECH_LOAD.VW__STG_INDIV as
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__STG_INDIV
* PURPOSE: VIEW TO LOAD INDIV TABLE
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER      JIRA         DESCRIPTION
* ----          ---------      ----         -----------
* 2023-04-27    N. GAITHER     N/A          INITIAL VERSION
* 2023-06-06    N. GAITHER     TRVES-423    REVERTED CHANGES TO INPUT COLUMNS
*                                           FOR GENDER_TYPE_CD AND GOVT_ID NOW THAT
*                                           VW_PARTY_CR_BATCH HAS CORRECTED COLUMN NAMES
* 2023-06-21    N. GAITHER     TRVES-447    REMOVING dma_pander_ind
*****************************************************************************************/
SELECT
    c.cr_indiv_key
    ,c.indiv_key
    ,c.title
    ,c.prefix_name
    ,c.first_name
    ,c.middle_name
    ,c.last_name
    ,c.suffix as suffix_name
    ,c.dob as dob
    ,c.gender_code as gender_type_cd
    ,c.indiv_govt_id as govt_id
    ,c.invalid_dob_flag as invalid_dob_ind
    ,c.invalid_govt_id_flag as invalid_govt_id_ind
    ,c.vulgar_name_flag as vulgar_name_ind
    ,c.deceased_flag as deceased_ind
    ,c.file_id
    ,c.record_id
FROM MARTECH_LOAD.VW_PARTY_CR_BATCH c
WHERE cr_indiv_key IS NOT NULL;