CREATE OR REPLACE VIEW MARTECH_LOAD.VW__STG_PHONE
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__STG_PHONE
* PURPOSE: VIEW TO LOAD PHONE TABLE
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER      JIRA         DESCRIPTION
* ----          ---------      ----         -----------
* 2023-04-27    N. GAITHER     N/A          INITIAL VERSION
* 2023-06-06    N. GAITHER     TRVES-422    CHANGED TO USE VW__SHR_PLW_SPERS_QUOTE_ADDR AND VW__SHR_PLW_SPERS_ADDR_HS
* 2023-06-07    N. GAITHER     TRVES-397    ADDED SFMC MOBILE NUMBERS
* 2023-06-12    N. GAITHER     TRVES-434    ADDED INVALID_FMT_IND LOGIC TO INCLUDE PHONE NUMBERS THAT HAVE LENGTH > 10
* 2023-06-16    N. GAITHER     TRVES-186    ADDED OPR SOURCES
* 2023-07-31    N. GAITHER     TRVES-597    ADDED TEALIUM_EVT PHONE
* 2023-07-31    A. WHITE       TRVES-674    UPDATED cleansed_phone COLUMN
* 2023-12-12    Y. TAWK        TRVES-490    ADDED MARTECH_V.VW__PLW_QUOTE_TRN_SPERS_ADR PHONE
* 2024-02-16    Y. TAWK        TRVES-606    USE VW__PLW_QUOTE_SPERS_ADR VS VW__SHR_PLW_SPERS_QUOTE_ADDR
*                                           USE VW__PLW_SPERS_ADR_HS VS VW__SHR_PLW_SPERS_ADDR_HS
*                                           USE VW__OPR_CALL_TRN_FACT VS VW__SHR_OPR_CALL_TRANS
*                                           USE VW__OPR_IVR_CALL_FACT VS VW__SHR_OPR_IVR_CALL_TRANS
*****************************************************************************************/
AS
WITH cte_ALL_PHONE
----------------------------------
-- TESTING SECTION
-- ----------------------------------
-- AS (SELECT 1 as file_id, 1 as record_id,  1 as burst_id, 1 as source_id,'+44(0)1214960949'  as input_phone,'' as phone_extension,  'Y' as expected_invalid_fmt_ind --First digit of exchange (the three digits following area code) begins with 0 or 1
-- UNION ALL
--     SELECT 1 as file_id, 2 as record_id,  1 as burst_id, 1 as source_id,'(0808) 157 0942'  as input_phone,NULL  as phone_extension, 'Y' as expected_invalid_fmt_ind   --First digit of exchange (the three digits following area code) begins with 0 or 1
-- UNION ALL
--     SELECT 1 as file_id, 3 as record_id,  1 as burst_id, 1 as source_id, '0289018920' as input_phone, NULL as phone_extension, 'Y' as expected_invalid_fmt_ind  --area_cd first character is 0/1
-- UNION ALL
--     SELECT 1 as file_id, 4 as record_id,  1 as burst_id, 1 as source_id, '8185057o15' as input_phone, NULL as phone_extension, 'Y' as expected_invalid_fmt_ind  --not all numeric
-- UNION ALL
--     SELECT 1 as file_id, 5 as record_id,  1 as burst_id, 1 as source_id, '818505715' as input_phone, NULL as phone_extension, 'Y' as expected_invalid_fmt_ind  --less than 10  characters
-- UNION ALL
--     SELECT 1 as file_id, 6 as record_id,  1 as burst_id, 1 as source_id, '(898) 515-1212' as input_phone, NULL as phone_extension, 'Y' as expected_invalid_fmt_ind  --area_cd second character is 9
-- UNION ALL
--     SELECT 1 as file_id, 7 as record_id,  1 as burst_id, 1 as source_id, '(811) 515-1212' as input_phone, NULL as phone_extension, 'Y' as expected_invalid_fmt_ind  -- area_cd second character and thirst character is the same
-- UNION ALL
--     SELECT 1 as file_id, 8 as record_id,  1 as burst_id, 1 as source_id, '(818) 023-1212' as input_phone, NULL as phone_extension, 'Y' as expected_invalid_fmt_ind  -- First digit of exchange (the three digits following area code) begins with 0 or 1
-- UNION ALL
--     SELECT 1 as file_id, 9 as record_id,  1 as burst_id, 1 as source_id, '(818) 011-1212' as input_phone, NULL as phone_extension, 'Y' as expected_invalid_fmt_ind  -- The last two digits of exchange are 11
-- UNION ALL
--     SELECT 1 as file_id, 10 as record_id,  1 as burst_id, 1 as source_id, '911' as input_phone, NULL as phone_extension, 'Y' as expected_invalid_fmt_ind  -- 911
-- UNION ALL
--     SELECT 1 as file_id, 11 as record_id,  1 as burst_id, 1 as source_id, '411' as input_phone, NULL as phone_extension, 'Y' as expected_invalid_fmt_ind  -- 911
-- UNION ALL
--     SELECT 1 as file_id, 12 as record_id,  1 as burst_id, 1 as source_id, '(802) 555-0101' as input_phone, NULL as phone_extension, 'Y' as expected_invalid_fmt_ind  -- xchange 555 and first two digit of station 01
-- UNION ALL
--     SELECT 1 as file_id, 13 as record_id,  1 as burst_id, 1 as source_id, '9876543210' as input_phone, NULL as phone_extension, 'Y' as expected_invalid_fmt_ind  --9876543210
-- UNION ALL
--     SELECT 1 as file_id, 14 as record_id,  1 as burst_id, 1 as source_id, '(777) 777-7777' as input_phone, NULL as phone_extension, 'Y' as expected_invalid_fmt_ind  -- All digits are the same number
-- UNION ALL
--     SELECT 1 as file_id, 15 as record_id,  1 as burst_id, 1 as source_id, '(508) 573-2366' as input_phone, NULL as phone_extension, 'N' as expected_invalid_fmt_ind  -- A good random phone number
-- UNION ALL
--     SELECT 1 as file_id, 16 as record_id,  1 as burst_id, 1 as source_id, '44 (508) 573-2366' as input_phone, NULL as phone_extension, 'Y' as expected_invalid_fmt_ind  -- More than 10 character
--     ),

--------------------------------------------------
-- ACTUAL SECTION  -  Getting the Phone Data
--------------------------------------------------
 AS (
SELECT  source_id, file_id, record_id,  1 as burst_id, MOBILENUMBER as input_phone, NULL as phone_extension
FROM MARTECH_LOAD.VW_STG_SFMC_SMS_BOUNCE 
WHERE IFNULL(MOBILENUMBER, '') <> ''
GROUP BY source_id, file_id, record_id, MOBILENUMBER
UNION ALL
SELECT  source_id, file_id, record_id,  1 as burst_id, MOBILENUMBER as input_phone, NULL as phone_extension
FROM MARTECH_LOAD.VW_STG_SFMC_SMS_SENT
WHERE IFNULL(MOBILENUMBER, '') <> ''
GROUP BY source_id, file_id, record_id, MOBILENUMBER
UNION ALL
SELECT  source_id, file_id, record_id,  1 as burst_id, MOBILENUMBER as input_phone, NULL as phone_extension
FROM MARTECH_LOAD.VW_STG_SFMC_SMS_MOBILEOPTIN
WHERE IFNULL(MOBILENUMBER, '') <> ''
GROUP BY source_id, file_id, record_id, MOBILENUMBER
UNION ALL
SELECT  source_id, file_id, record_id,  1 as burst_id, MOBILENUMBER as input_phone, NULL as phone_extension
FROM MARTECH_LOAD.VW_STG_SFMC_SMS_MOBILEOPTOUT
WHERE IFNULL(MOBILENUMBER, '') <> ''
GROUP BY source_id, file_id, record_id, MOBILENUMBER
UNION ALL
SELECT  source_id, file_id, record_id,  1 as burst_id, MBL_TEL_NBR as input_phone, NULL as phone_extension
FROM MARTECH_LOAD.VW_STG_MDM_AGENT 
WHERE IFNULL(MBL_TEL_NBR, '') <> ''
GROUP BY source_id, file_id, record_id, MBL_TEL_NBR
UNION ALL
SELECT  source_id, file_id, record_id,  2 as burst_id, OTHTEL_NBR as input_phone, NULL as phone_extension
FROM MARTECH_LOAD.VW_STG_MDM_AGENT 
WHERE IFNULL(OTHTEL_NBR, '') <> ''
GROUP BY source_id, file_id, record_id, OTHTEL_NBR
UNION ALL
SELECT  source_id, file_id, record_id,  3 as burst_id, BUS_TEL_NBR as input_phone, NULL as phone_extension
FROM MARTECH_LOAD.VW_STG_MDM_AGENT 
WHERE IFNULL(BUS_TEL_NBR, '') <> ''
GROUP BY source_id, file_id, record_id, BUS_TEL_NBR
UNION ALL
SELECT  source_id, file_id, record_id,  1 as burst_id, MAIL_TEL_NBR as input_phone, NULL as phone_extension
FROM MARTECH_LOAD.VW_STG_MDM_INDV 
WHERE IFNULL(MAIL_TEL_NBR, '') <> ''
GROUP BY source_id, file_id, record_id, MAIL_TEL_NBR
UNION ALL
SELECT  source_id, file_id, record_id,  2 as burst_id, RES_TEL_NBR as input_phone, NULL as phone_extension
FROM MARTECH_LOAD.VW_STG_MDM_INDV 
WHERE IFNULL(RES_TEL_NBR, '') <> ''
GROUP BY source_id, file_id, record_id, RES_TEL_NBR
UNION ALL
SELECT  source_id, file_id, record_id,  3 as burst_id, CELL_TEL_NBR as input_phone, NULL as phone_extension
FROM MARTECH_LOAD.VW_STG_MDM_INDV 
WHERE IFNULL(CELL_TEL_NBR, '') <> ''
GROUP BY source_id, file_id, record_id, CELL_TEL_NBR
UNION ALL
SELECT  source_id, file_id, record_id,  1 as burst_id, PHONENUMBER as input_phone, NULL as phone_extension
FROM MARTECH_LOAD.VW_STG_QQ_INSURED_OR_PRINCIPAL
WHERE IFNULL(PHONENUMBER, '') <> ''
GROUP BY source_id, file_id, record_id, PHONENUMBER
UNION ALL
SELECT SOURCE_ID, FILE_ID, RECORD_ID, MAX(BURST_ID) AS BURST_ID, INPUT_PHONE, MAX(PHONE_EXTENSION) AS PHONE_EXTENSION FROM
(SELECT  -2 AS source_id, -2 AS file_id, row_number() over (order by SPERS_SYSKEY, SPERS_ADR_TYP, SPERS_ADR_HS_SQ_NBR) AS record_id,  1 as burst_id, SPERS_TEL_NBR as input_phone, NULL as phone_extension
FROM MARTECH_V.VW__PLW_SPERS_ADR_HS
WHERE IFNULL(SPERS_TEL_NBR, '') <> '')
GROUP BY source_id, file_id, record_id, INPUT_PHONE
UNION ALL
SELECT SOURCE_ID, FILE_ID, RECORD_ID, MAX(BURST_ID) AS BURST_ID, INPUT_PHONE, MAX(PHONE_EXTENSION) AS PHONE_EXTENSION FROM
(SELECT  -3 AS source_id, -3 AS file_id, row_number() over (order by QUOTE_SPERS_SYSKEY, SPERS_ADR_TYP) AS record_id,  1 as burst_id, SPERS_TEL_NBR as input_phone, NULL as phone_extension
FROM MARTECH_V.VW__PLW_QUOTE_SPERS_ADR
WHERE IFNULL(SPERS_TEL_NBR, '') <> '')
GROUP BY source_id, file_id, record_id, INPUT_PHONE
 UNION ALL
SELECT SOURCE_ID, FILE_ID, RECORD_ID, MAX(BURST_ID) AS BURST_ID, INPUT_PHONE, MAX(PHONE_EXTENSION) AS PHONE_EXTENSION FROM
(SELECT  -4 AS source_id, -4 AS file_id, row_number() over (order by CALL_ID,CALL_TRN_SQ_NBR) AS record_id,  1 as burst_id, autom_nbr_id as input_phone, NULL as phone_extension
FROM MARTECH_V.VW__OPR_CALL_TRN_FACT
WHERE IFNULL(autom_nbr_id, '') <> '')
GROUP BY source_id, file_id, record_id, INPUT_PHONE
UNION ALL
SELECT SOURCE_ID, FILE_ID, RECORD_ID, MAX(BURST_ID) AS BURST_ID, INPUT_PHONE, MAX(PHONE_EXTENSION) AS PHONE_EXTENSION FROM
(SELECT  -5 AS source_id, -5 AS file_id, row_number() over (order by SESS_KEY,CALL_INTT_SQ_NBR,CALL_ROLE_DESC) AS record_id,  1 as burst_id, autom_nbr_id as input_phone, NULL as phone_extension
FROM MARTECH_V.VW__OPR_IVR_CALL_FACT
WHERE IFNULL(autom_nbr_id, '') <> '')
GROUP BY source_id, file_id, record_id, INPUT_PHONE
 UNION ALL
SELECT SOURCE_ID, FILE_ID, RECORD_ID, MAX(BURST_ID) AS BURST_ID, INPUT_PHONE, MAX (PHONE_EXTENSION) AS PHONE_EXTENSION
  FROM (SELECT  -6 AS SOURCE_ID, -6 AS FILE_ID, ROW_NUMBER() OVER (ORDER BY QUOTE_SPERS_SYSKEY, SPERS_ADR_TYP) AS RECORD_ID,  1 AS BURST_ID, SPERS_TEL_NBR AS INPUT_PHONE, NULL AS PHONE_EXTENSION
          FROM MARTECH_V.VW__PLW_QUOTE_TRN_SPERS_ADR
         WHERE IFNULL(SPERS_TEL_NBR, '') <> '')
 GROUP BY SOURCE_ID, FILE_ID, RECORD_ID, INPUT_PHONE
UNION ALL
SELECT source_id, file_id, record_id, 1 as burst_id, lower(TBL.Message:detail:data:udo:user_phone::varchar) as INPUT_PHONE, null as phone_extension
FROM (SELECT TB.FILE_ID, TB.RECORD_ID, TB.SOURCE_ID, PARSE_JSON(F.VALUE:Sns.Message) AS Message
        FROM MARTECH_LOAD.VW_STG_TEALIUM_EVT TB 
           , LATERAL FLATTEN (INPUT=> PARSE_JSON(TB.JSON_TEXT), PATH=>'Records') F
        ) TBL
GROUP BY source_id, file_id, record_id, lower(TBL.Message:detail:data:udo:user_phone::varchar)
--UNION ALL
--SELECT  source_id, file_id, record_id,  1 as burst_id, phone as input_phone, NULL as phone_extension
--FROM MARTECH_LOAD.vw_stg_imoe_file 
--WHERE IFNULL(phone, '') <> ''
--GROUP BY source_id, file_id, record_id, phone

),

----------------------------------
-- END OF ACTUAL SECTION
----------------------------------
     CTE_HYG1 AS (
         -- remove all non-numeric character
         SELECT file_id,
                record_id,
                burst_id,
                source_id,
                phone_extension,
                TRIM(input_phone) AS input_phone,
                REGEXP_REPLACE(COLLATE(TRIM(input_phone),''), '[^0-9]')  as hyg1
         FROM cte_ALL_PHONE
     ),
     CTE_HYG2 AS (
         -- if first digit is zero or 1, remove it
         SELECT file_id,
                record_id,
                burst_id,
                source_id,
                phone_extension,
                input_phone,
                CASE WHEN LENGTH (hyg1) > 10 AND LEFT(hyg1, 1) IN ('0', '1') THEN SUBSTRING(hyg1, 2, LEN(hyg1) - 1) ELSE hyg1 END as cleansed_phone
         FROM CTE_HYG1
     )
--      CTE_HYG3 AS (
--          -- nullifying if the length is less than 10
--          SELECT file_id,
--                 record_id,
--                 burst_id,
--                 source_id,
--                 phone_extension,
--                 input_phone,
--                 CASE WHEN len(hyg2) < 10 THEN null ELSE hyg2 END as hyg3
--          FROM CTE_HYG2
--      ),
         -- phone must be numeric
    -- first 10 characters cannot be the repeated of 0/1/etc.
--      CTE_HYG4 AS (
--          SELECT file_id,
--                 record_id,
--                 burst_id,
--                 source_id,
--                 phone_extension,
--                 input_phone,
--                 CAST(
--                 CASE    WHEN hyg2 SIMILAR TO '[0-9]+'
--                         AND CHARINDEX(LEFT(hyg2, 10),
--                                       '0000000000-1111111111-2222222222-3333333333-4444444444-5555555555-6666666666-7777777777-8888888888-9999999999') =
--                             0
--                         THEN hyg2 END AS VARCHAR(25))
--                 as cleansed_phone
--          FROM CTE_HYG2
--      )
     --parse out area_cd, exchange, stn
     ,CTE_VALIDATE AS (
         SELECT file_id,
                record_id,
                burst_id,
                source_id,
                phone_extension,
                input_phone,
                cleansed_phone,
                left(cleansed_phone, 3) as area_cd,
                substring(cleansed_phone, 4, 3) as exchg,
                substring(cleansed_phone, 7, 4) as stn
         FROM CTE_HYG2
     )

-- comment the line below after testing is done
--   , test AS (

SELECT file_id,
       record_id,
       burst_id,
       source_id,
       cast(left(phone_extension, 5) AS VARCHAR(5))  AS phone_extension,
       cast(left(cleansed_phone, 20) AS VARCHAR(20)) AS phone_num,
       cast(left(input_phone, 100) AS VARCHAR(100))    AS orig_phone_num,
       cast(case
                when cleansed_phone is null then 'Y' -- nullified phone by hygiene rule above
                when cleansed_phone NOT RLIKE '[0-9]+' then 'Y'-- not all numeric
                when len(cleansed_phone) <> 10 then 'Y'-- less than 10  characters
                when left(area_cd, 1) in ('0', '1') then 'Y' -- area_cd first character is 0/1
                when substring(area_cd, 2, 1) = '9' then 'Y'-- area_cd second  character is 9
                when substring(area_cd, 2, 1) = substring(area_cd, 3, 1) then 'Y'-- area_cd second character and thirst character is the same
                when left(exchg, 1) in ('0', '1')
                    then 'Y' --o        First digit of exchange (the three digits following area code) begins with 0 or 1
                when right(exchg, 2) = '11' then 'Y' --o        The last two digits of exchange are 11
                when area_cd in ('911', '411') then 'Y' -- area code is 911, 411
                when exchg in ('911', '411') then 'Y'-- exchg is 911, 411
                when exchg = '555' and left(stn, 2) like '01%'
                    then 'Y' --o        Exchange 555 and first two digit of station 01
                when area_cd = exchg and exchg = left(stn, 3) and right(stn, 1) = right(area_cd, 1)
                    then 'Y' --o        All digits are the same number
                when area_cd + exchg + stn = '9876543210' then 'Y'
                else 'N' -- valid
           END as VARCHAR(1))
           as invalid_fmt_ind
FROM CTE_VALIDATE

-- --comment out this section after testing
-- )
-- SELECT case when p.expected_invalid_fmt_ind != t.invalid_fmt_ind THEN 'FAIL' ELSE 'OK' END as test_result,
-- p.expected_invalid_fmt_ind,
-- t.invalid_fmt_ind,
-- p.input_phone as input_phone,
-- t.phone_num,
-- t.phone_extension,
-- t.invalid_fmt_ind
-- from test t join cte_ALL_PHONE p  on t.record_id = p.record_id
