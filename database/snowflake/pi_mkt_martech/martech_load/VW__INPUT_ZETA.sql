CREATE OR REPLACE VIEW MARTECH_LOAD.VW__INPUT_ZETA AS 
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__INPUT_ZETA
* PURPOSE: VIEW INPUT FOR ZETA SOURCE DATA
* FLD ID : 52
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-10    Y. TAWK           N/A             INITIAL VERSION
* 2023-04-28    N. GAITHER        N/A             ADDED DEDUPING LOGIC
* 2023-05-15    Y. TAWK           TRVES-399       ADDED HASHED_VALUE
* 2023-06-06    N. GAITHER        TRVES-414       REMOVED NON-CR RELATED COLUMNS
* 2023-08-10    Y. TAWK           TRVES-628       ADDED NEW LOGIC
*****************************************************************************************/
SELECT EVENT_TYPE
     , EVENT_ID
     , EVENT_TIME
     , EMAIL
     , PROPERTIES
     , REASON
     , QUOTEID
     , COALESCE (FNAME, EVENT_FNAME, USER_FNAME) AS FNAME
     , COALESCE (LNAME, EVENT_LNAME, USER_LNAME) AS LNAME
     , CUSTOMER_ID
     , IS_SEED
     , SHA2(NVL(COALESCE (FNAME, EVENT_FNAME, USER_FNAME), '') || '^' || NVL(COALESCE (LNAME, EVENT_LNAME, USER_LNAME), '') || '^' || NVL(EMAIL ,'')) AS HASHED_VALUE
  FROM (SELECT T.EVENT_TYPE
             , T.EVENT_ID
             , T.EVENT_TIME
             , T.EMAIL
             , T.PROPERTIES
             , T.PROPERTIES:reason::VARCHAR AS REASON
             , T.PROPERTIES:campaign_codes.quoteid::VARCHAR AS QUOTEID
             , REPLACE (REPLACE (T.PROPERTIES:campaign_codes.fname::VARCHAR, '\\N',''), '\\n','') AS FNAME
             , REPLACE (REPLACE (T.PROPERTIES:campaign_codes.lname::VARCHAR, '\\N',''), '\\n','') AS LNAME
             , REPLACE (REPLACE (T.USER_ATTRIBUTES:event_fname::VARCHAR, '\\N',''), '\\n','') AS EVENT_FNAME
             , REPLACE (REPLACE (T.USER_ATTRIBUTES:event_lname::VARCHAR, '\\N',''), '\\n','') AS EVENT_LNAME
             , REPLACE (REPLACE (T.USER_ATTRIBUTES:fname::VARCHAR, '\\N',''), '\\n','') AS USER_FNAME
             , REPLACE (REPLACE (T.USER_ATTRIBUTES:lname::VARCHAR, '\\N',''), '\\n','') AS USER_LNAME
             , T.PROPERTIES:campaign_codes.customer_id::VARCHAR AS CUSTOMER_ID
             , T.PROPERTIES:is_seed::VARCHAR AS IS_SEED
          FROM (SELECT *
                     , ROW_NUMBER() OVER (PARTITION BY EVENT_ID ORDER BY EVENT_TIME DESC) AS RNK 
                  FROM ZETA_TRAVELERS_SHAREDB.DATASHARE.EVENTS_TRAVELERS WHERE UPPER(EVENT_TYPE) LIKE 'CAMPAIGN%') T
         WHERE T.RNK = 1) TBL
;