CREATE OR REPLACE VIEW MARTECH_LOAD.VW__PARTY_CR_REKEY AS
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__PARTY_CR_REKEY
* PURPOSE: INPUT VIEW FOR PARTY_CR TABLE BUILD DURING REKEY
* FLD ID : 4
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2024-05-13    Y. TAWK           TRVL-490        INITIAL VERSION
*****************************************************************************************/
   -- CATPURE ALL DATA MARKED FOR REKEY
SELECT n.*
  FROM MARTECH_LOAD.VW_PARTY_CR_BATCH n
 UNION ALL
    -- CATPURE DATA MARKED FOR REKEY, BUT FILTERED OUT WITH THE BR OF 18 MONTHS.
SELECT o.*
  FROM MARTECH_LOAD.TBL_TMP_PARTY_CR_FILTER O
 WHERE NOT EXISTS (SELECT 1
                     FROM MARTECH_LOAD.VW_PARTY_CR_BATCH CB
                    WHERE O.INPUT_SEQUENCE_NUMBER = CB.INPUT_SEQUENCE_NUMBER)
 UNION ALL
    -- ANY SOURCE NOT MARKED FOR REKEY WILL BE CAPTURED IN THIS SECTION. QQ_HISTORIC IS THE ONLY ONE FOR NOW.
SELECT o.*
  FROM MARTECH_LOAD.TBL_TMP_PARTY_CR o
  JOIN (SELECT source_id
          FROM MARTECH_LOAD.META_SOURCE
         WHERE cr_rekey_flag = 'N'
           AND UPPER(file_type) = 'INCREMENTAL') s
    ON o.source_id = s.source_id
 UNION ALL
 -- SECTION WILL NOT GENERATE ANY DATA. ALL SOURCES MARKED AS INCREMENTAL
SELECT o.*
  FROM MARTECH_LOAD.TBL_TMP_PARTY_CR o
  JOIN (SELECT s.source_id
             , df.file_id
			 , ROW_NUMBER() OVER (PARTITION BY s.source_id ORDER BY df.file_id DESC) as rank_num
          FROM MARTECH_LOAD.META_SOURCE s
          JOIN MARTECH_LOAD.META_DATA_FILE df
            ON s.source_id = df.object_id
         WHERE cr_rekey_flag = 'N'
           AND file_type = 'FULL_REFRESH') s
    ON o.source_id = s.source_id
   AND o.file_id = s.file_id
   AND s.rank_num = 1
;