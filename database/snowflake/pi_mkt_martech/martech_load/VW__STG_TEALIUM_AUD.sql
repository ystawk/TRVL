CREATE OR REPLACE VIEW MARTECH_LOAD.VW__STG_TEALIUM_AUD AS
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__STG_TEALIUM_AUD
* PURPOSE: TARGET LOAD VIEW FOR TEALIUM_AUD
* FLD ID : 66
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-07-27    Y. TAWK           TRVES-572       INITIAL VERSION
* 2023-12-13    Y. TAWK           TRVES-663       ADD PII KB attributes & 4 new columns
*****************************************************************************************/
WITH PARTY_DATA AS (SELECT XREF.FILE_ID 
                         , XREF.RECORD_ID
                         , PB.INDIV_KEY
                      FROM MARTECH_LOAD.PARTY_CR_DEDUP_XREF XREF
                      JOIN MARTECH_LOAD.META_BATCH_DATA_FILE DF
                        ON XREF.FILE_ID = DF.FILE_ID
                       AND DF.SOURCE_CODE = 'TEALIUM_AUD'
                      LEFT JOIN MARTECH_LOAD.VW_PARTY_CR_BATCH PB
                        ON XREF.HASHED_VALUE = PB.PASSTHROUGH)
SELECT PD.INDIV_KEY
     , E.EMAIL_KEY
     , TBL.Message:detail:properties:"6127"::VARCHAR AS current_session_id
     , TBL.Message:detail:properties:"6163"::VARCHAR AS current_visitor_id
     , TBL.Message:detail:property_sets:"6129"::VARIANT AS lifetime_session_ids
     , TBL.Message:detail:property_sets:"6146"::VARIANT AS lifetime_visitor_ids
     , TBL.Record:EventSource::VARCHAR AS eventsource
     , TBL.Record:EventSubscriptionArn::VARCHAR AS eventsubscriptionarn
     , TBL.Record:EventVersion::VARCHAR AS eventversion
     , TBL.Record:Sns:Type::VARCHAR AS type
     , TBL.Record:Sns:MessageId::VARCHAR AS message_id
     , TBL.Record:Sns:TopicArn::VARCHAR AS topic_arn
     , TBL.Record:Sns:Subject::VARCHAR AS subject
     , TBL.Message:"version"::VARCHAR AS VERSION
     , TBL.Message:id::VARCHAR AS id
     , TBL.Message:"detail-type"::VARCHAR AS detail_type
     , TBL.Message:source::VARCHAR AS source
     , TBL.Message:account::VARCHAR AS account
     , TBL.Message:time::TIMESTAMP AS time
     , TBL.Message:region::VARCHAR AS region
     , TBL.Message:resources::VARCHAR AS resources
     , TBL.Message:detail:metrics:"22"::VARCHAR AS lifetime_event_count
     , TBL.Message:detail:metrics:"15"::VARCHAR AS total_direct_visits
     , TBL.Message:detail:metrics:"16"::VARCHAR AS total_referred_visits
     , TBL.Message:detail:metrics:"28"::VARCHAR AS weeks_since_first_visit
     , TBL.Message:detail:metrics:"29"::VARCHAR AS average_visits_per_week
     , TBL.Message:detail:metrics:"5248"::VARCHAR AS count_of_email_sha256
     , TBL.Message:detail:metrics:"21"::VARCHAR AS lifetime_visit_count
     , TBL.Message:detail:metrics:"25"::VARCHAR AS total_time_spent_on_site_in_minutes
     , TBL.Message:detail:metrics:"26"::VARCHAR AS average_visit_duration_in_minutes
     , TBL.Message:detail:dates:"23"::VARCHAR AS first_visit
     , TBL.Message:detail:dates:"24"::VARCHAR AS last_visit
     , TBL.Message:detail:dates:audience_travelers_main_101_count_ts::VARCHAR AS audience_travelers_main_101_count_ts
     , TBL.Message:detail:dates:audience_travelers_main_102_count_ts::VARCHAR AS audience_travelers_main_102_count_ts
     , TBL.Message:detail:dates:audience_travelers_main_103_count_ts::VARCHAR AS audience_travelers_main_103_count_ts
     , TBL.Message:detail:dates:audience_travelers_main_104_count_ts::VARCHAR AS audience_travelers_main_104_count_ts
     , TBL.Message:detail:dates:audience_travelers_main_105_count_ts::VARCHAR AS audience_travelers_main_105_count_ts
     , TBL.Message:detail:dates:audience_travelers_main_106_count_ts::VARCHAR AS audience_travelers_main_106_count_ts
     , TBL.Message:detail:dates:last_visit_start_ts::VARCHAR AS last_visit_start_ts
     , TBL.Message:detail:properties:"17"::VARCHAR AS last_event_url
     , TBL.Message:detail:properties:"5242"::VARCHAR AS first_email_sha256
     , TBL.Message:detail:properties:"5244"::VARCHAR AS latest_email_sha256
     , TBL.Message:detail:properties:"5256"::VARCHAR AS vr_str_visitor_id_overall
     , TBL.Message:detail:properties:"5279"::VARCHAR AS prospect_id
     , TBL.Message:detail:properties:"5281"::VARCHAR AS channel
     , TBL.Message:detail:properties:"5283"::VARCHAR AS traffic_source
     , TBL.Message:detail:properties:"5285"::VARCHAR AS active_line_of_business
     , TBL.Message:detail:properties:"5337"::VARCHAR AS ga_client_id
     , TBL.Message:detail:properties:"5339"::VARCHAR AS user_agent
     , TBL.Message:detail:properties:"54"::VARCHAR AS lifetime_devices_used_favorite
     , TBL.Message:detail:properties:"5543"::VARCHAR AS ga_property_id
     , TBL.Message:detail:properties:"56"::VARCHAR AS lifetime_browser_types_used_favorite
     , TBL.Message:detail:properties:"5780"::VARCHAR AS first_name
     , TBL.Message:detail:properties:"5782"::VARCHAR AS last_name
     , TBL.Message:detail:properties:"5784"::VARCHAR AS email
     , TBL.Message:detail:properties:"58"::VARCHAR AS lifetime_operating_systems_used_favorite
     , TBL.Message:detail:properties:"60"::VARCHAR AS lifetime_platforms_used_favorite
     , TBL.Message:detail:properties:"62"::VARCHAR AS lifetime_browser_versions_used_favorite
     , TBL.Message:detail:properties:account::VARCHAR AS properties_account
     , TBL.Message:detail:properties:profile::VARCHAR AS profile
     , TBL.Message:detail:properties:visitor_id::VARCHAR AS visitor_id
     , TBL.Message:detail:flags:"27"::VARCHAR AS returning_visitor
     , TBL.Message:detail:flags:"5260"::VARCHAR AS existing_customer_direct_marketing
     , TBL.Message:detail:flags:"5262"::VARCHAR AS existing_customer_non_direct_marketing
     , TBL.Message:detail:flags:"5264"::VARCHAR AS recent_quote_direct_marketing
     , TBL.Message:detail:flags:"5266"::VARCHAR AS recent_quote_non_direct_marketing
     , TBL.Message:detail:flags:"5268"::VARCHAR AS recent_abandoned_quote_fmr
     , TBL.Message:detail:flags:"5287"::VARCHAR AS quote_purchase_visitor
     , TBL.Message:detail:flags:"5289"::VARCHAR AS quote_submitted_visitor
     , TBL.Message:detail:flags:"5291"::VARCHAR AS quote_started_visitor
     , TBL.Message:detail:flags:"5293"::VARCHAR AS quote_abandoner
     , TBL.Message:detail:flags:"5295"::VARCHAR AS quote_purchase_abandoner
     , TBL.Message:detail:replaces::VARCHAR AS replaces
     , TBL.Message:detail:audiences::VARCHAR AS audiences
     , TBL.Message:detail:badges::VARCHAR AS badges
     , TBL.Message:detail:property_sets::VARCHAR AS property_sets
     , TBL.Message:detail:property_sets:"5246"::VARCHAR AS property_sets_email_sha256
     , TBL.Message:detail:metric_sets:"55":"Android"::VARCHAR AS lifetime_devices_used_android
     , TBL.Message:detail:metric_sets:"55":"iPhone"::VARCHAR AS lifetime_devices_used_iphone
     , TBL.Message:detail:metric_sets:"55":"Mac desktop"::VARCHAR AS lifetime_devices_used_mac_desktop
     , TBL.Message:detail:metric_sets:"55":"Windows desktop"::VARCHAR AS lifetime_devices_used_windows_desktop
     , TBL.Message:detail:metric_sets:"57":"Chrome"::VARCHAR AS lifetime_browser_types_used_chrome
     , TBL.Message:detail:metric_sets:"57":"Edge"::VARCHAR AS lifetime_browser_types_used_edge
     , TBL.Message:detail:metric_sets:"57":"Firefox"::VARCHAR AS lifetime_browser_types_used_firefox
     , TBL.Message:detail:metric_sets:"57":"Safari"::VARCHAR AS lifetime_browser_types_used_safari
     , TBL.Message:detail:metric_sets:"59":"Android"::VARCHAR AS lifetime_operating_systems_used_android
     , TBL.Message:detail:metric_sets:"59":"iOS"::VARCHAR AS lifetime_operating_systems_used_ios
     , TBL.Message:detail:metric_sets:"59":"Mac OS X"::VARCHAR AS lifetime_operating_systems_used_mac_os_x
     , TBL.Message:detail:metric_sets:"59":"Windows"::VARCHAR AS lifetime_operating_systems_used_windows
     , TBL.Message:detail:metric_sets:"61":"browser"::VARCHAR AS lifetime_platforms_used_browser
     , TBL.Message:detail:metric_sets:"63":"Chrome"::VARCHAR AS lifetime_browser_versions_used_chrome
     , TBL.Message:detail:metric_sets:"63":"Edge"::VARCHAR AS lifetime_browser_versions_used_edge
     , TBL.Message:detail:metric_sets:"63":"Firefox"::VARCHAR AS lifetime_browser_versions_used_firefox
     , TBL.Message:detail:creation_ts::VARCHAR AS creation_ts
     , TBL.Message:detail:_id::VARCHAR AS tealium_var_id
     , TBL.Message:detail:expire_at::VARCHAR AS expire_at
     , TBL.Message:detail:secondary_ids:"5222"::VARCHAR AS secondary_id_email_sha256
     , TBL.Message:detail:_dctrace::VARCHAR AS tealium_var_dctrace
     , TBL.Message:detail:new_visitor::VARCHAR AS new_visitor
     , TBL.Message:detail:audiences_joined_at:travelers_main_101::VARCHAR AS audience_travelers_main_101_joined_ts
     , TBL.Message:detail:audiences_joined_at:travelers_main_102::VARCHAR AS audience_travelers_main_102_joined_ts
     , TBL.Message:detail:audiences_joined_at:travelers_main_103::VARCHAR AS audience_travelers_main_103_joined_ts
     , TBL.Message:detail:audiences_joined_at:travelers_main_104::VARCHAR AS audience_travelers_main_104_joined_ts
     , TBL.Message:detail:audiences_joined_at:travelers_main_105::VARCHAR AS audience_travelers_main_105_joined_ts
     , TBL.Message:detail:audiences_joined_at:travelers_main_106::VARCHAR AS audience_audience_travelers_main_106_joined_ts
     , TBL.Message:detail:_visits_expire_at:"1690848000000"::VARCHAR AS visits_expire_at_1690848000000
     , TBL.Message:detail:_visits_expire_at:"1693526400000"::VARCHAR AS visits_expire_at_1693526400000
     , TBL.Message:detail:_visits_expire_at:"1698796800000"::VARCHAR AS visits_expire_at_1698796800000
     , TBL.Message:detail:_visits_expire_at:"1706745600000"::VARCHAR AS visits_expire_at_1706745600000
     , TBL.Message:detail:_visits_expire_at:"1709251200000"::VARCHAR AS visits_expire_at_1709251200000
     , TBL.Message:detail:_visits_expire_at:"1719792000000"::VARCHAR AS visits_expire_at_1719792000000
     , TBL.Message:detail:last_visit_id::VARCHAR AS last_visit_id
     , TBL.Record:Sns:Timestamp::VARCHAR AS timestamp
     , TBL.Record:Sns:Signature::VARCHAR AS signature
     , TBL.Record:Sns:SignatureVersion::VARCHAR AS signatureversion
     , TBL.Record:Sns:SigningCertUrl::VARCHAR AS signingcerturl
     , TBL.Record:Sns:UnsubscribeUrl::VARCHAR AS unsubscribeurl
     , TBL.Record:Sns:MessageAttributes::VARCHAR AS messageattributes
     , TBL.FILE_ID AS FILE_ID
     , TBL.RECORD_ID AS RECORD_ID
  FROM (SELECT TB.*, F.VALUE AS RECORD, PARSE_JSON(F.VALUE:Sns.Message) AS Message
          FROM MARTECH_LOAD.VW_STG_TEALIUM_AUD TB 
             , LATERAL FLATTEN (INPUT=> PARSE_JSON(TB.JSON_TEXT), PATH=>'Records') F
       ) TBL
  LEFT JOIN PARTY_DATA PD
    ON TBL.FILE_ID = PD.FILE_ID
   AND TBL.RECORD_ID = PD.RECORD_ID
  LEFT JOIN MARTECH_T.EMAIL E
    ON LOWER(TRIM(TBL.Message:detail:properties:"5784"::varchar)) = E.ORIG_EMAIL_TXT
;