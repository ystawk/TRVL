CREATE OR REPLACE VIEW MARTECH_LOAD.VW__STG_EMAIL
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__STG_EMAIL
* PURPOSE: VIEW TO LOAD EMAIL TABLE
* FLD ID : N/A
* CHANGE LOG:
* DATE          DEVELOPER      JIRA         DESCRIPTION
* ----          ---------      ----         -----------
* 2023-04-27    N. GAITHER     N/A          INITIAL VERSION
* 2023-06-06    N. GAITHER     TRVES-422    CHANGED TO USE VW__SHR_GATEWAY_NAMED_INSURED_EMAIL
* 2023-07-24    N. GAITHER     TRVES-575    ADDING TEALIUM_EVT EMAILS
* 2023-12-13    Y. TAWK        TRVES-663    ADDING TEALIUM_AUD EMAILS
* 2024-02-16    Y. TAWK        TRVES-606    USE VW__GATEWAY_NI_EMAIL_REQ VS VW__SHR_GATEWAY_NAMED_INSURED_EMAIL
*****************************************************************************************/
AS
WITH cte_ALL_EMAIL
----------------------------------
-- TESTING SECTION
----------------------------------
-- AS (SELECT 1 as file_id, 1 as record_id,  1 as burst_id, 1 as source_id,  'maibox1@promo.yahoo.co.uk' as email , 'N' as expected_invalid_fmt_ind
-- UNION ALL   SELECT 1 as file_id, 2 as record_id,1 as burst_id, 1 as source_id,  'blah@yahoo.com' as email, 'Y' as expected_invalid_fmt_ind -- match with invalid mailbox
-- UNION ALL   SELECT 1 as file_id, 3 as record_id, 1 as burst_id, 1 as source_id,  'mailbox1@yahoo.co1' as email, 'Y' as expected_invalid_fmt_ind --invalid domain
-- UNION ALL   SELECT 1 as file_id, 4 as record_id,  1 as burst_id, 1 as source_id,  'ttran.vt@gmail.com' as email, 'N' as expected_invalid_fmt_ind
-- UNION ALL   SELECT 1 as file_id, 5 as record_id,  1 as burst_id, 1 as source_id,  'Abc.example.com' as email, 'Y' as expected_invalid_fmt_ind -- no @
-- UNION ALL   SELECT 1 as file_id, 6 as record_id,  1 as burst_id, 1 as source_id,  'A@b@c@example.com' as email, 'Y' as expected_invalid_fmt_ind -- multiple @
-- UNION ALL   SELECT 1 as file_id, 7 as record_id,  1 as burst_id, 1 as source_id,  'a"b(c)d,e:f;g<h>i[j\k]l@example.com ' as email, 'Y' as expected_invalid_fmt_ind -- invalid mailbox
-- UNION ALL   SELECT 1 as file_id, 8 as record_id,  1 as burst_id, 1 as source_id,  'just"not"right@example.com' as email, 'Y' as expected_invalid_fmt_ind -- invalid mailbox
-- UNION ALL   SELECT 1 as file_id, 9 as record_id,  1 as burst_id, 1 as source_id,  'this is"not\allowed@example.com' as email, 'Y' as expected_invalid_fmt_ind -- invalid mailbox
-- UNION ALL   SELECT 1 as file_id, 17 as record_id,  1 as burst_id, 1 as source_id,  '"much.more unusual"@example.com' as email, 'Y' as expected_invalid_fmt_ind
-- UNION ALL   SELECT 1 as file_id, 10 as record_id,  1 as burst_id, 1 as source_id,  'john..doe@example.com' as email, 'N' as expected_invalid_fmt_ind -- double dot should be replaced
-- UNION ALL   SELECT 1 as file_id, 11 as record_id,  1 as burst_id, 1 as source_id,  'john.doe@example..com' as email, 'N' as expected_invalid_fmt_ind
-- UNION ALL   SELECT 1 as file_id, 12 as record_id,  1 as burst_id, 1 as source_id,  'niceandsimple@example.com' as email, 'N' as expected_invalid_fmt_ind
-- UNION ALL   SELECT 1 as file_id, 13 as record_id,  1 as burst_id, 1 as source_id,  'very.common@example.com' as email, 'N' as expected_invalid_fmt_ind
-- UNION ALL   SELECT 1 as file_id, 14 as record_id,  1 as burst_id, 1 as source_id,  'a.little.lengthy.but.fine@dept.example.com' as email, 'N' as expected_invalid_fmt_ind
-- UNION ALL   SELECT 1 as file_id, 15 as record_id,  1 as burst_id, 1 as source_id,  'disposable.style.email.with+symbol@example.com' as email, 'N' as expected_invalid_fmt_ind
-- UNION ALL   SELECT 1 as file_id, 16 as record_id,  1 as burst_id, 1 as source_id,  'other.email-with-dash@example.com' as email, 'N' as expected_invalid_fmt_ind
-- UNION ALL   SELECT 1 as file_id, 17 as record_id,  1 as burst_id, 1 as source_id,  'd.c.evans@evansopticalengineerin' as email, 'Y' as expected_invalid_fmt_ind
-- ),
-- ------------------------------------------
-- ACTUAL SECTION - GETTING ALL THE DATA
---------------------------------------------
AS (
SELECT  -1 as source_id, -1 as file_id, row_number() over (order by GATEWAY_TRN_KEY, GATEWAY_NI_SEQ_NBR, GATEWAY_QUOTE_VRSN_SEQ_NBR, GATEWAY_NI_EMAIL_SEQ_NBR) as record_id, 1 as burst_id, lower(GATEWAY_EMAILADDR) as email
FROM MARTECH_V.VW__GATEWAY_NI_EMAIL_REQ 
WHERE TRIM(IFNULL(GATEWAY_EMAILADDR, '')) <> ''
UNION ALL
SELECT  source_id, file_id, record_id, 1 as burst_id, lower(EMAIL_ADDR_TXT) as email
FROM MARTECH_LOAD.VW_STG_MDM_AGENT
WHERE TRIM(IFNULL(EMAIL_ADDR_TXT, '')) <> ''
UNION ALL
SELECT  source_id, file_id, record_id, 1 as burst_id, lower(EMAIL_ADR) as email
FROM MARTECH_LOAD.VW_STG_MDM_INDV
WHERE TRIM(IFNULL(EMAIL_ADR, '')) <> ''
UNION ALL
SELECT  source_id, file_id, record_id, 1 as burst_id, lower(EMAIL_ADR) as email
FROM MARTECH_LOAD.VW_STG_QQ_HISTORIC
WHERE TRIM(IFNULL(EMAIL_ADR, '')) <> ''
UNION ALL
SELECT  source_id, file_id, record_id, 1 as burst_id, lower(EMAILADDR) as email
FROM MARTECH_LOAD.VW_STG_QQ_INSURED_OR_PRINCIPAL
WHERE TRIM(IFNULL(EMAILADDR, '')) <> ''
UNION ALL
SELECT  source_id, file_id, record_id, 1 as burst_id, lower(EMAIL) as email
FROM MARTECH_LOAD.VW_STG_ZETA
WHERE TRIM(IFNULL(EMAIL, '')) <> ''
UNION ALL
SELECT  source_id, file_id, record_id, 1 as burst_id, lower(EMAILADDRESS) as email
FROM MARTECH_LOAD.VW_STG_SFMC_EMAIL_OPEN
WHERE TRIM(IFNULL(EMAILADDRESS, '')) <> ''
UNION ALL
SELECT  source_id, file_id, record_id, 1 as burst_id, lower(EMAILADDRESS) as email
FROM MARTECH_LOAD.VW_STG_SFMC_EMAIL_BOUNCE
WHERE TRIM(IFNULL(EMAILADDRESS, '')) <> ''
UNION ALL
SELECT  source_id, file_id, record_id, 1 as burst_id, lower(EMAILADDRESS) as email
FROM MARTECH_LOAD.VW_STG_SFMC_EMAIL_CLICKS
WHERE TRIM(IFNULL(EMAILADDRESS, '')) <> ''
UNION ALL
SELECT  source_id, file_id, record_id, 1 as burst_id, lower(EMAILADDRESS) as email
FROM MARTECH_LOAD.VW_STG_SFMC_EMAIL_SENT
WHERE TRIM(IFNULL(EMAILADDRESS, '')) <> ''
UNION ALL
SELECT  source_id, file_id, record_id, 1 as burst_id, lower(EMAILADDRESS) as email
FROM MARTECH_LOAD.VW_STG_SFMC_EMAIL_NOT_SENT
WHERE TRIM(IFNULL(EMAILADDRESS, '')) <> ''
UNION ALL
SELECT  source_id, file_id, record_id, 1 as burst_id, lower(EMAILADDRESS) as email
FROM MARTECH_LOAD.VW_STG_SFMC_EMAIL_UNSUB
WHERE TRIM(IFNULL(EMAILADDRESS, '')) <> ''
UNION ALL
SELECT source_id, file_id, record_id, 1 as burst_id, lower(TBL.Message:detail:data:udo:Email::varchar) as email
FROM (SELECT TB.FILE_ID, TB.RECORD_ID, TB.SOURCE_ID, PARSE_JSON(F.VALUE:Sns.Message) AS Message
        FROM MARTECH_LOAD.VW_STG_TEALIUM_EVT TB 
           , LATERAL FLATTEN (INPUT=> PARSE_JSON(TB.JSON_TEXT), PATH=>'Records') F
        ) TBL
WHERE TRIM(IFNULL(TBL.Message:detail:data:udo:Email::varchar, '')) <> ''
UNION ALL
SELECT source_id, file_id, record_id, 1 as burst_id, lower(TBL.Message:detail:properties:"5784"::varchar) as email
FROM (SELECT TB.FILE_ID, TB.RECORD_ID, TB.SOURCE_ID, PARSE_JSON(F.VALUE:Sns.Message) AS Message
        FROM MARTECH_LOAD.VW_STG_TEALIUM_AUD TB 
           , LATERAL FLATTEN (INPUT=> PARSE_JSON(TB.JSON_TEXT), PATH=>'Records') F
        ) TBL
WHERE TRIM(IFNULL(TBL.Message:detail:properties:"5784"::varchar, '')) <> ''
--UNION ALL
--SELECT  source_id, file_id, record_id, 2 as burst_id, email_address_2 as email
--FROM stg.vw_stg_constituent1_file 
--WHERE IFNULL(email_address_2, '') <> ''
--UNION ALL
--SELECT  source_id, file_id, record_id, 3 as burst_id, email_address_3 as email
--FROM stg.vw_stg_constituent1_file 
--WHERE IFNULL(email_address_3, '') <> ''
),
cte_hygiene_pass_1 AS (
     -- fix typo invalid character and newline
       SELECT lower(LTRIM(RTRIM((replace(replace(replace(replace(replace(replace(email, ',', '.'), '..', '.'), '@@', '@'),CHR(9),''),CHR(10),''),CHR(13),''))))) as clean1
      ,lower(email) as email
      , file_id, record_id, burst_id, source_id
        from cte_ALL_EMAIL
)
, cte_hygiene_pass_2 AS (
       -- fix dommain typo
       SELECT  CASE
              WHEN RIGHT(clean1, 4) IN ( '.cmo','.con','.col','.c0m')
                      THEN left(clean1, len(clean1) - 4) || '.com'
              WHEN RIGHT(clean1, 5) IN ('.conm','.colm','.comm','.ccom','.coom','.co0m','.com0','.0com')
                      THEN left(clean1, len(clean1) - 5) || '.com'
              WHEN RIGHT(clean1, 4) = '.eud'
                      THEN left(clean1, len(clean1) - 4) || '.edu'
              WHEN RIGHT(clean1, 4) IN  ('.ogv','.g0v')
                      THEN left(clean1, len(clean1) - 4) || '.gov'
              WHEN RIGHT(clean1, 4) IN ('.ogr','.0rg')
                      THEN left(clean1, len(clean1) - 4) || '.org'
              WHEN RIGHT(clean1, 4) = '.nte'
                      THEN left(clean1, len(clean1) - 4) || '.net'
              WHEN RIGHT(clean1, 5) IN ('.mill','.mail')
                      THEN left(clean1, len(clean1) - 5) || '.mil'
              ELSE clean1
              END as cleansed_email
            , email, file_id, record_id, burst_id, source_id
       FROM cte_hygiene_pass_1
)
   ,cte_hygiene_pass_3 AS (
       -- parse out email variable (ex: maibox1@promo.yahoo.co.uk)
       SELECT  file_id, record_id, burst_id, source_id, email
              , cleansed_email--ex: maibox1@promo.yahoo.co.uk
            , SPLIT_PART(cleansed_email,'@',1) as mailbox --mailbox1
            -- sub-domain: anything between @ and the last . (case statement: account for email@testdomain where no . found after @)
            , CASE WHEN len(cleansed_email) - CHARINDEX('.', REVERSE(cleansed_email)) - CHARINDEX('@', cleansed_email) >0
                    THEN SUBSTRING(cleansed_email, CHARINDEX('@',cleansed_email) + 1, len(cleansed_email) - CHARINDEX('.', REVERSE(cleansed_email)) - CHARINDEX('@', cleansed_email))
                    ELSE '' END as sub_domain -- promo.yahoo.co
             -- domain: anything after the last .
            --,reverse(split_part(reverse(SPLIT_PART(cleansed_email,'@',2)),'.' ,1)) as domain_name -- uk
            ,SUBSTRING(cleansed_email,CHARINDEX('@',cleansed_email)+1)   as domain_name -- promo.yahoo.co.uk
        FROM cte_hygiene_pass_2
)
-- comment the line below after testing is done
-- , test AS (
-- Validation: setting invalid flag
    select file_id
         , record_id
         , burst_id
         , source_id
         , TRIM(email)          as orig_email_txt
         , TRIM(cleansed_email) as email_txt
         , mailbox    -- test only
         , sub_domain -- test only
         , domain_name
         , CAST(CASE
             -- ^           start of string

             -- Mailbox, portion of email to the left of @ sign, must have more than 1 character
            -- [A-Za-z0-9]                          The email must start with A-Z (case insensitive) or 0-9 -
            -- [A-Za-z0-9.!#$%&'*+/=\\?^_`{|}~-]+   Followed by at least 1 instance of  A-Z(case insensitive), 0-9, or .!#$%&'*+/=?^_`{|}~-
             -- @{1}                                only one @

            -- ([A-Za-z0-9])    Followed by A-Z (case insensitive) or 0-9
            -- ([A-Za-z0-9-]?)  Followed by 0 to 1 instance  A-Z (case insensitive), 0-9, or -
            --  ([A-Za-z0-9\\._-]*) Followed by optional .A-Z (case insensitive), 0-9, _ , or - repeated characters
            -- top level domain
            --  [.]     single .
            -- ([A-Za-z]{2,}    Top level domain must be .A-Z (case insensitive) repeated characters
           WHEN email_txt regexp '^([A-Za-z0-9][A-Za-z0-9.!#$%&''*+/=\\?^_`{|}~-]+)@{1}([A-Za-z0-9])([A-Za-z0-9-]?)([A-Za-z0-9\\._-]*)[.]([A-Za-z]{2,})$'  = True
        -- check mailbox against invalid mailbox list --WHEN mailbox not in ('111','123','AOL',...) THEN 'Y'
          AND invalid_mailbox.value is null
        -- check top level domain against invalid domain list --WHEN sub_domain not in ('-','1','111','123','2','BLAH','HERE','Invalid',...) THEN 'Y'
          AND  invalid_subdomain.value is null
        THEN 'N'    ELSE 'Y' END AS CHAR(1)
            )-- Y mean Invalid
    AS invalid_fmt_ind
    from cte_hygiene_pass_3
LEFT JOIN (SELECT '111' as value UNION ALL
 SELECT '123' as value UNION ALL
 SELECT 'AOL' as value UNION ALL
 SELECT 'BLAH' as value UNION ALL
 SELECT 'HERE' as value UNION ALL
 SELECT 'INFO' as value UNION ALL
 SELECT 'Invalid_Mail' as value UNION ALL
 SELECT 'NOBODY' as value UNION ALL
 SELECT 'NODOMAIN' as value UNION ALL
 SELECT 'NONE' as value UNION ALL
 SELECT 'NOSPAM' as value UNION ALL
 SELECT 'POSTMASTER' as value UNION ALL
 SELECT 'SOMEONE' as value UNION ALL
 SELECT 'TEST' as value UNION ALL
 SELECT 'UGSPLM' as value UNION ALL
 SELECT 'XXX' as value UNION ALL
 SELECT 'aa' as value UNION ALL
 SELECT 'aaa' as value UNION ALL
 SELECT 'abc' as value UNION ALL
 SELECT 'abuse' as value UNION ALL
 SELECT 'addressedit' as value UNION ALL
 SELECT 'admin' as value UNION ALL
 SELECT 'administrator' as value UNION ALL
 SELECT 'alerts' as value UNION ALL
 SELECT 'blacklist' as value UNION ALL
 SELECT 'blank' as value UNION ALL
 SELECT 'bulkmail' as value UNION ALL
 SELECT 'devnull' as value UNION ALL
 SELECT 'didnotprovide' as value UNION ALL
 SELECT 'do me' as value UNION ALL
 SELECT 'do not mail' as value UNION ALL
 SELECT 'domain' as value UNION ALL
 SELECT 'domerg' as value UNION ALL
 SELECT 'domtech' as value UNION ALL
 SELECT 'email' as value UNION ALL
 SELECT 'example' as value UNION ALL
 SELECT 'ftp' as value UNION ALL
 SELECT 'helpdesck' as value UNION ALL
 SELECT 'honeypot' as value UNION ALL
 SELECT 'info' as value UNION ALL
 SELECT 'mail' as value UNION ALL
 SELECT 'mailer-daemon' as value UNION ALL
 SELECT 'missingemail' as value UNION ALL
 SELECT 'no' as value UNION ALL
 SELECT 'noc' as value UNION ALL
 SELECT 'noemail' as value UNION ALL
 SELECT 'none' as value UNION ALL
 SELECT 'noone' as value UNION ALL
 SELECT 'notprovided' as value UNION ALL
 SELECT 'null' as value UNION ALL
 SELECT 'placeholder' as value UNION ALL
 SELECT 'private' as value UNION ALL
 SELECT 'service' as value UNION ALL
 SELECT 'someone' as value UNION ALL
 SELECT 'spam' as value UNION ALL
 SELECT 'spamtrap' as value UNION ALL
 SELECT 'support' as value UNION ALL
 SELECT 'supportteam' as value UNION ALL
 SELECT 'team' as value UNION ALL
 SELECT 'techsupport' as value UNION ALL
 SELECT 'temp' as value UNION ALL
 SELECT 'test' as value UNION ALL
 SELECT 'unknown' as value UNION ALL
 SELECT 'usenet' as value UNION ALL
 SELECT 'user' as value UNION ALL
 SELECT 'uucp' as value UNION ALL
 SELECT 'www' as value UNION ALL
 SELECT 'yahoo'as value ) invalid_mailbox
    on lower(invalid_mailbox.value) = lower(cte_hygiene_pass_3.mailbox)
LEFT JOIN  (SELECT  '-' as value UNION ALL
 SELECT '1' as value UNION ALL
 SELECT '111' as value UNION ALL
 SELECT '123' as value UNION ALL
 SELECT '2' as value UNION ALL
 SELECT 'BLAH' as value UNION ALL
 SELECT 'HERE' as value UNION ALL
 SELECT 'Invalid' as value UNION ALL
 SELECT 'NO' as value UNION ALL
 SELECT 'NONE' as value UNION ALL
 SELECT 'NOSPAM' as value UNION ALL
 SELECT 'TEST' as value UNION ALL
 SELECT 'THERE' as value UNION ALL
 SELECT 'XXX' as value UNION ALL
 SELECT 'YOU' as value UNION ALL
 SELECT 'aa' as value UNION ALL
 SELECT 'aaa' as value UNION ALL
 SELECT 'do not' as value UNION ALL
 SELECT 'do.not' as value UNION ALL
 SELECT 'domain' as value UNION ALL
 SELECT 'noemail' as value UNION ALL
 SELECT 'none' as value UNION ALL
 SELECT 'nowhere' as value UNION ALL
 SELECT 'null' as value UNION ALL
 SELECT 'privacy' as value UNION ALL
 SELECT 'private' as value UNION ALL
 SELECT 'provided' as value UNION ALL
 SELECT 'somewhere' as value UNION ALL
 SELECT 'spam' as value UNION ALL
 SELECT 'unknown' as value UNION ALL
 SELECT 'way' as value UNION ALL
 SELECT 'xyz'as value  ) invalid_subdomain
    on lower(invalid_subdomain.value) = lower(cte_hygiene_pass_3.sub_domain)
--comment out this section after testing
-- )
-- SELECT case when e.expected_invalid_fmt_ind != t.invalid_fmt_ind THEN 'FAIL' ELSE 'OK' END as test_result,
-- e.expected_invalid_fmt_ind,
-- t.invalid_fmt_ind,
-- e.email as original_email,
-- t.email_txt,
-- t.mailbox,
-- t.sub_domain,
-- t.domain_name
-- from test t join cte_ALL_EMAIL e  on t.record_id = e.record_id;