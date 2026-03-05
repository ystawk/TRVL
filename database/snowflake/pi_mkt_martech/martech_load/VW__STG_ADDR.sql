create or replace view MARTECH_LOAD.VW__STG_ADDR as
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__STG_ADDR
* PURPOSE: VIEW TO LOAD ADDR TABLE
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER      JIRA         DESCRIPTION
* ----          ---------      ----         -----------
* 2023-04-27    N. GAITHER     N/A          INITIAL VERSION
* 2023-05-16    N. GAITHER     TRVES-388    REMOVED COA_IND AND US_NCOA FIELDS
*****************************************************************************************/
SELECT
     c.cr_addr_key
    ,c.address_line1
    ,c.address_line2
    ,c.address_line3
    ,CAST(NULL as VARCHAR(500)) as address_line4
    ,CAST(NULL as VARCHAR(500)) as address_line5
    ,CAST(NULL as VARCHAR(500)) as address_line6
    ,CAST(NULL as VARCHAR(500)) as building_name_1
    ,CAST(NULL as VARCHAR(500)) as building_name_2
    ,CAST(NULL as VARCHAR(500)) as formatted_locality_1
    ,CAST(NULL as VARCHAR(500)) as formatted_locality_2
    ,c.city
    ,c.zip_code as postal_cd
    ,c.zip4
    ,c.state_cd as state_province_cd
    ,CAST(NULL as VARCHAR(500)) as state_prov_terr
    ,hg_input_country_code as country_cd
    ,CAST(NULL as VARCHAR(500)) as locale_cd
    ,CAST(NULL as VARCHAR(500)) as org_name
    ,CAST(NULL as VARCHAR(500)) as alt_org_name
    ,CAST(NULL as VARCHAR(500)) as addr_quality_cd -- international
    ,CAST(NULL as VARCHAR(500)) as addr_assignment_type_cd -- international
    ,CAST(NULL as VARCHAR(500)) as addr_assignment_level  -- international
    ,c.us_cmra_confirmation_ind as cmra_ind
    ,c.dpv_confirmation_ind as us_dpv_confirmation_ind
    ,c.us_carrier_route
    ,c.us_deliv_pt as us_delivery_point_digits
    ,c.us_deliv_pt_check_digit as us_delivery_point_digits_check_digit
    ,c.us_state_fips_code as us_state_fips_cd
    ,c.us_county_fips_code as us_county_fips_cd
    ,c.us_lacs_ind
    ,c.us_record_type as us_rec_type
    ,c.us_elot_sequence_number as us_elot_seq_num
    ,c.us_elot_ad_flag as us_elot_ad_ind
    ,c.us_default_highrise_ind
    ,c.us_dpv_false_positive_ind
    ,c.us_dpv_footnote_1
    ,c.us_dpv_footnote_2
    ,c.us_dpv_footnote_3
    ,c.us_lacslink_ind
    ,c.us_lacslink_return_code as us_lacslink_return_cd
    ,c.us_suitelink_return_code as us_suitelink_return_cd
    ,c.us_dsf2_delivery_type
    ,c.us_dsf2_no_stats_ind
    ,c.us_dsf2_business_ind
    ,c.us_dsf2_drop_ind
    ,c.us_dsf2_drop_count
    ,c.us_dsf2_throwback_ind
    ,c.us_dsf2_seasonal_ind
    ,c.us_dsf2_vacant_ind
    ,c.us_dsf2_educational_ind
    ,c.us_dsf2_record_type as us_dsf2_rec_type
    ,c.us_pmb_designator
    ,c.us_pmb_number as us_pmb_num
    ,c.vulgar_address_flag as vulgar_address_ind
    ,c.address_type_indicator as kb_address_type_indicator
    ,CAST(NULL as VARCHAR(500)) as ca_delivery_mode_type -- canadian
    ,CAST(NULL as VARCHAR(500)) as ca_result_cd -- canadian
    ,CAST(NULL as VARCHAR(500)) as ca_dlvry_mode_num -- canadian
    ,CAST(NULL as VARCHAR(500)) as ca_dlvry_installation_area -- canadian
    ,CAST(NULL as VARCHAR(500)) as ca_dlvry_installation_cd -- canadian
    ,CAST(NULL as VARCHAR(500)) as ca_dlvry_installation_qualifier -- canadian
    ,c.PRISON_FLAG as prison_addr_ind
    ,c.file_id
    ,c.record_id
FROM MARTECH_LOAD.VW_PARTY_CR_BATCH c
WHERE c.cr_addr_key IS NOT NULL;