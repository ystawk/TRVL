CREATE OR REPLACE VIEW MARTECH_V.VW__SHR_ZETA AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__SHR_ZETA
* PURPOSE: VIEW SHARE FOR ZETA.
* FLD ID : 
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-07-12    Y. TAWK           TRVES-531       INITIAL VERSION
* 2023-08-04    N. GAITHER        TRVES-601       ADDING MISSING COLUMNS TO CONSUMPTION
* 2023-08-15    N. GAITHER        TRVES-617       REMOVING EMAIL
*****************************************************************************************/
SELECT Z.EVENT_ID
     , Z.EVENT_TYPE
     , Z.EVENT_TIME
     , Z.INDIV_KEY
     , Z.EMAIL_KEY
     , Z.PROPERTIES
     , Z.FIRST_NAME
     , Z.LAST_NAME
     , Z.QUOTE_ID
     , T.SITE_ID
     , T.RESOURCE_TYPE
     , T.RESOURCE_ID
     , T.RECSET
     , T.REC_GROUP
     , T.REC_POSITION
     , T.CAMPAIGN_NAME
     , T.CAMPAIGN_ID
     , T.CHANNEL
     , T.CAMPAIGN_TAGS
     , T.CAMPAIGN_CODES
     , T.CAMPAIGN_TRACKING_CODES
     , T.CAMPAIGN_TYPE
     , T.MESSAGE_UID
     , T.SUBJECT_LINE
     , T.BATCH
     , T.USER_ID
     , T.GEO_SUBDIVISION
     , T.GEO_COUNTRY
     , T.GEO_CITY
     , T.GEO_LATITUDE
     , T.GEO_LONGITUDE
     , T.USER_AGENT
     , T.BROWSER_NAME
     , T.BROWSER_VERSION
     , T.OS_NAME
     , T.OS_VERSION
     , T.DEVICE_TYPE
     , T.URL
     , T.ORIGINAL_URL
     , T."SESSION"
     , T.USER_ATTRIBUTES
     , T."FILE"
     , T.VERSION_NAME
     , T.ABTEST_VERSION
     , T.SCOPED_USER_ATTRIBUTE
     , T.ETL_TIME
     , Z.FILE_ID
     , Z.RECORD_ID
     , Z.CREATE_PROCESS_LOG_ID
     , Z.UPDATE_PROCESS_LOG_ID
  FROM MARTECH_T.ZETA Z
  JOIN (SELECT *
             , ROW_NUMBER() OVER (PARTITION BY EVENT_ID ORDER BY EVENT_TIME DESC) AS RNK 
          FROM ZETA_TRAVELERS_SHAREDB.DATASHARE.EVENTS_TRAVELERS
         WHERE UPPER(EVENT_TYPE) LIKE 'CAMPAIGN%') T
    ON Z.EVENT_ID = T.EVENT_ID
   AND T.RNK = 1
;