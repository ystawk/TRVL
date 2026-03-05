"""
--  Change Log
--  Date        Name        Comment
---------------------------------------------------------------------------
--  11/25/2018   Youssef     Initial Version
--  01/18/2023   Youssef     TRVES-460 TRVES-654
--  03/05/2024   Youssef     TRVES-665 TRVES-677
--  05/17/2024   Youssef     TRVES-491 ADD BUILD_PARTY_CR_TABLE FOR PERFORMANCE IMPROVEMENT FOR REKEY
---------------------------------------------------------------------------

"""

###########################################  START HEADER

import argparse
from sys import exit
#Import ETL Framework Libraries
#   ETL DB
import getLoadConfig
from sqlalchemy import text

successCode = 0
errorCode = 1
InvalidArgsCode = 2

###########################################  END HEADER
###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-queryid','--queryid', help='Description', required=True)
parser.add_argument('-batch_name','--batch_name', help='Description', required=False)

args = parser.parse_args()
queryId = args.queryid
batch_name = args.batch_name

#Validate Required Fields
if queryId is None:
    print("queryId argument is required")
    exit(InvalidArgsCode)
elif batch_name is None:
	batch_name ='daily_update'

print ('|| Looking for queryId : ' + str(queryId))
LoadEngine = getLoadConfig.LoadEngine
###########################################  END ARGUMENT VALIDATION
### queryId XREF_ISN_MID
if queryId.upper() == 'LOAD_PARTY_CR_DEDUP_XREF':
    print ('|| queryId Found : ' + str(queryId))
    print ('|| Executing ...!')
    ## Set Queries to run
    sqlQuery = """DELETE FROM MARTECH_LOAD.PARTY_CR_DEDUP_XREF WHERE 1=1;"""
    
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)
    
    ## Set Queries to run
    sqlQuery = """
                INSERT INTO MARTECH_LOAD.PARTY_CR_DEDUP_XREF (
                      FILE_ID
                    , RECORD_ID
                    , BURST_ID
                    , HASHED_VALUE
                    , INPUT_USER_1)
                SELECT
                       CI.FILE_ID 
                     , CI.RECORD_ID 
                     , CAST(RIGHT(CI.INPUT_SEQUENCE_NUMBER,2) AS BIGINT) AS BURST_ID
                     , CI.HASHED_VALUE
                     , CI.INPUT_USER_1
                  FROM MARTECH_LOAD.VW_CDI_INPUT CI
                  WHERE CI.HASHED_VALUE IS NOT NULL;
               """
    
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)
    
    ## Set Queries to run
    sqlQuery = """INSERT INTO MARTECH_LOAD.PARTY_CR_DEDUP_XREF_HIST
    SELECT FILE_ID, RECORD_ID, BURST_ID, HASHED_VALUE, INPUT_USER_1, CURRENT_TIMESTAMP AS CREATE_DATE
    FROM MARTECH_LOAD.PARTY_CR_DEDUP_XREF;"""
    
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)
elif queryId.upper() == 'LOAD_CR_ID_CHANGE':
    print ('|| queryId Found : ' + str(queryId))
    print ('|| Executing ...!')
    ## Set Queries to run
    sqlQuery = """
                TRUNCATE TABLE MARTECH_T.CR_ID_CHANGE
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)
    
    ## Set Queries to run
    sqlQuery = """
                INSERT INTO MARTECH_T.CR_ID_CHANGE 
                SELECT * FROM MARTECH_LOAD.VW__STG_CR_ID_CHANGE
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

## TRVES-460
elif queryId.upper() == 'BUILD_OPR_CALL_TRN_FACT':
    print ('|| queryId Found : ' + str(queryId))
    print ('|| Executing ...!')
    
    ## Set THE TRANSACTION DATA FOR PROCESSING
    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_CALL_TRN_FACT AS
                SELECT F.CALL_ID
                     , F.CALL_TRN_SQ_NBR
                     , F.CALL_TMSTMP
                     , F.AUTOM_NBR_ID
                     , F.PLW_POL_SYSKEY
                     , F.TRM_SQ_NBR
                     , F.TOLL_FREE_NBR
                     , F.CALL_DT
                     , P.PHONE_KEY
                 FROM PI_RPM_RPMOPR_PROD.RPMOPR_PUB_V.CALL_TRN_FACT F
                 LEFT JOIN MARTECH_T.PHONE P
                   ON TRIM(F.AUTOM_NBR_ID) = P.ORIG_PHONE_NUM
                WHERE F.CALL_TMSTMP >= '2015-01-01';
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)
    
    ## LINK THE ORIGINAL PHONE NMBER TO ALL POSSIBLE PHONE KEYS BASED ON CLEAN PHONE NUMBER
    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_PHONE_KEY_LINKAGE AS
                SELECT P.PHONE_KEY MAIN_PHONE_KEY
                     , ALLP.PHONE_KEY LNK_PHONE_KEY
                     , P.PHONE_NUM
                 FROM MARTECH_T.PHONE P
                 JOIN MARTECH_T.PHONE ALLP
                   ON P.PHONE_NUM = ALLP.PHONE_NUM
                  AND NULLIF (TRIM (P.PHONE_NUM), '') IS NOT NULL
                  AND P.INVALID_FMT_IND = 'N'
                ;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_CALL_TRN_FACT_PHONE_LINK AS
                SELECT CTF.CALL_ID
                     , CTF.CALL_TRN_SQ_NBR
                     , CTF.CALL_TMSTMP
                     , CTF.PHONE_KEY
                     , PL.LNK_PHONE_KEY
                 FROM TEMP_SCHM.TMP_CALL_TRN_FACT CTF
                 JOIN TEMP_SCHM.TMP_PHONE_KEY_LINKAGE PL
                   ON CTF.PHONE_KEY = PL.MAIN_PHONE_KEY
                ;
               """
    ### Execute Query
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    ### Link on MDM_INDV
    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_CALL_TRN_FACT_MDM_INDV AS
                SELECT CTF.CALL_ID
                     , CTF.CALL_TRN_SQ_NBR
                     , MI.INDIV_KEY
                     , 'MDM_INDV' AS INDIV_KEY_SOURCE_CD
                  FROM TEMP_SCHM.TMP_CALL_TRN_FACT_PHONE_LINK CTF
                  JOIN MARTECH_T.MDM_INDV MI
                    ON CTF.LNK_PHONE_KEY = COALESCE (MI.CELL_PHONE_KEY, MI.RES_PHONE_KEY, MI.MAIL_PHONE_KEY)
                   AND MI.INDIV_KEY IS NOT NULL 
               QUALIFY ROW_NUMBER () OVER (PARTITION BY CTF.CALL_ID, CTF.CALL_TRN_SQ_NBR
                                               ORDER BY CASE WHEN CTF.CALL_TMSTMP BETWEEN MI.ROW_STRT_TMSTMP AND MI.ROW_END_TMSTMP 
                                                             THEN 1 ELSE 2 
                                                         END
                                                      , MI.MDM_PERS_ID DESC NULLS LAST
                                                      , MI.FILE_ID DESC
                                                      , MI.RECORD_ID DESC) = 1
                ;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    ### Link on policy
    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_CALL_TRN_FACT_POL_PRE AS
                SELECT CTF.CALL_ID
                     , CTF.CALL_TRN_SQ_NBR
                     , CTF.CALL_TMSTMP
                     , CTF.PLW_POL_SYSKEY
                     , CTF.TRM_SQ_NBR
                  FROM TEMP_SCHM.TMP_CALL_TRN_FACT CTF
                 WHERE NOT EXISTS (SELECT 1
                                     FROM TEMP_SCHM.TMP_CALL_TRN_FACT_MDM_INDV FMI
                                    WHERE CTF.CALL_ID = FMI.CALL_ID
                                      AND CTF.CALL_TRN_SQ_NBR = FMI.CALL_TRN_SQ_NBR)
                   AND CTF.PLW_POL_SYSKEY IS NOT NULL
                ;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_CALL_TRN_FACT_POL AS
                SELECT CTF.CALL_ID
                     , CTF.CALL_TRN_SQ_NBR
                     , CTF.CALL_TMSTMP
                     , CTF.PLW_POL_SYSKEY
                     , CTF.TRM_SQ_NBR
                     , PST.INDIV_KEY
                     , 'PLW_SPERS_TERM_HS' AS INDIV_KEY_SOURCE_CD
                  FROM TEMP_SCHM.TMP_CALL_TRN_FACT_POL_PRE CTF
                  JOIN (SELECT PLW_POL_SYSKEY, TRM_SQ_NBR, INDIV_KEY, SPERS_ROLE_CD, PLW_CYC_DT, ROW_OFS_CYC_DT
                          FROM MARTECH_T.PLW_SPERS_TERM_HS
                         WHERE INDIV_KEY IS NOT NULL) PST
                    ON CTF.PLW_POL_SYSKEY = PST.PLW_POL_SYSKEY
                   AND CTF.TRM_SQ_NBR = PST.TRM_SQ_NBR
               QUALIFY ROW_NUMBER() OVER (PARTITION BY CTF.CALL_ID, CTF.CALL_TRN_SQ_NBR
                                              ORDER BY CASE WHEN CTF.CALL_TMSTMP BETWEEN PST.PLW_CYC_DT AND PST.ROW_OFS_CYC_DT THEN 1
                                                            ELSE 2
                                                        END
                                                     , CASE PST.SPERS_ROLE_CD
                                                            WHEN 'NI' THEN 1
                                                            WHEN 'IFS' THEN 2
                                                            WHEN 'NIS' THEN 3
                                                            WHEN 'VHDR' THEN 4
                                                            ELSE 5
                                                        END
                                                     , PST.PLW_POL_SYSKEY DESC
                                                     , PST.TRM_SQ_NBR DESC) = 1
                ;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    ### Link on PLW_QUOTE_TRN_SPERS
    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_CALL_TRN_FACT_QUOTE_TRN_SPERS_PRE AS
                SELECT CTF.CALL_ID
                     , CTF.CALL_TRN_SQ_NBR
                     , CTF.CALL_TMSTMP
                     , CTF.PHONE_KEY
                     , CTF.LNK_PHONE_KEY
                  FROM TEMP_SCHM.TMP_CALL_TRN_FACT_PHONE_LINK CTF
                 WHERE NOT EXISTS (SELECT 1
                                     FROM TEMP_SCHM.TMP_CALL_TRN_FACT_MDM_INDV FMI
                                    WHERE CTF.CALL_ID = FMI.CALL_ID
                                      AND CTF.CALL_TRN_SQ_NBR = FMI.CALL_TRN_SQ_NBR)
                   AND NOT EXISTS (SELECT 1
                                     FROM TEMP_SCHM.TMP_CALL_TRN_FACT_POL FP
                                    WHERE CTF.CALL_ID = FP.CALL_ID
                                      AND CTF.CALL_TRN_SQ_NBR = FP.CALL_TRN_SQ_NBR)
                ;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_CALL_TRN_FACT_QUOTE_TRN_SPERS AS
                SELECT CTF.CALL_ID
                     , CTF.CALL_TRN_SQ_NBR
                     , CTF.CALL_TMSTMP
                     , CTF.PHONE_KEY
                     , QTS.INDIV_KEY
                     , 'PLW_QUOTE_TRN_SPERS' AS INDIV_KEY_SOURCE_CD
                  FROM TEMP_SCHM.TMP_CALL_TRN_FACT_QUOTE_TRN_SPERS_PRE CTF
                  JOIN MARTECH_T.PLW_QUOTE_TRN_SPERS QTS
                    ON CTF.LNK_PHONE_KEY = COALESCE (QTS.MAIL_PHONE_KEY, QTS.RES_PHONE_KEY, QTS.MRPT_PHONE_KEY, QTS.RRPT_PHONE_KEY)
                   AND QTS.INDIV_KEY IS NOT NULL
                QUALIFY ROW_NUMBER () OVER (PARTITION BY CTF.CALL_ID, CTF.CALL_TRN_SQ_NBR
                                                ORDER BY CASE WHEN CTF.CALL_TMSTMP > QTS.TRM_SPERS_SRC_DT THEN 1 ELSE 2 END
                                                    , QTS.QUOTE_SYSKEY DESC
                                                    , QTS.QUOTE_SQ_NBR DESC
                                                    , QTS.QUOTE_SPERS_SYSKEY DESC
                                                    , QTS.FILE_ID DESC
                                                    , QTS.RECORD_ID DESC) = 1
                ;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    ### Create Conformed table and get CMPGN_DIM_KEY
    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_OPR_CALL_TRN_FACT AS
                SELECT CTF.*
                     , COALESCE (MI.INDIV_KEY, TFP.INDIV_KEY, TFS.INDIV_KEY) AS INDIV_KEY
                     , COALESCE (MI.INDIV_KEY_SOURCE_CD, TFP.INDIV_KEY_SOURCE_CD, TFS.INDIV_KEY_SOURCE_CD) AS INDIV_KEY_SOURCE_CD
                     , CMPGN.CMPGN_DIM_KEY
                  FROM TEMP_SCHM.TMP_CALL_TRN_FACT CTF
                  LEFT JOIN TEMP_SCHM.TMP_CALL_TRN_FACT_MDM_INDV MI
                    ON CTF.CALL_ID = MI.CALL_ID
                   AND CTF.CALL_TRN_SQ_NBR = MI.CALL_TRN_SQ_NBR
                  LEFT JOIN TEMP_SCHM.TMP_CALL_TRN_FACT_POL TFP
                    ON CTF.CALL_ID = TFP.CALL_ID
                   AND CTF.CALL_TRN_SQ_NBR = TFP.CALL_TRN_SQ_NBR
                  LEFT JOIN TEMP_SCHM.TMP_CALL_TRN_FACT_QUOTE_TRN_SPERS TFS
                    ON CTF.CALL_ID = TFS.CALL_ID
                   AND CTF.CALL_TRN_SQ_NBR = TFS.CALL_TRN_SQ_NBR
                  LEFT JOIN PI_RPSTRY_FMR_PROD.FMR_T.CMPGN
                    ON TRIM (CMPGN.CMPGN_TOLL_FREE_NBR) = TRIM (CTF.TOLL_FREE_NBR)
                   AND CTF.CALL_DT BETWEEN CMPGN.CMPGN_SQ_EFF_DT AND CMPGN.CMPGN_SQ_EXP_DT
                   AND UPPER (SUBSTRING (CMPGN.CMPGN_ID, 1, 2)) = 'TL'
                   AND CMPGN.CMPGN_ID_SQ_NBR = 0
                ;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)
    
    sqlQuery = """
                TRUNCATE TABLE MARTECH_T.OPR_CALL_TRN_FACT;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    sqlQuery = """
                INSERT INTO MARTECH_T.OPR_CALL_TRN_FACT (CALL_ID, CALL_TRN_SQ_NBR, CALL_TMSTMP, AUTOM_NBR_ID, PLW_POL_SYSKEY, TRM_SQ_NBR, TOLL_FREE_NBR
	                                                     , CALL_DT, PHONE_KEY, INDIV_KEY, INDIV_KEY_SOURCE_CD, CMPGN_DIM_KEY)
                SELECT CALL_ID
                     , CALL_TRN_SQ_NBR
                     , CALL_TMSTMP
                     , AUTOM_NBR_ID
                     , PLW_POL_SYSKEY
                     , TRM_SQ_NBR
                     , TOLL_FREE_NBR
	                   , CALL_DT
                     , PHONE_KEY
                     , INDIV_KEY
                     , INDIV_KEY_SOURCE_CD
                     , CMPGN_DIM_KEY
                  FROM TEMP_SCHM.TMP_OPR_CALL_TRN_FACT;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)    


## TRVES-665
elif queryId.upper() == 'BUILD_OPR_IVR_CALL_FACT':
    print ('|| queryId Found : ' + str(queryId))
    print ('|| Executing ...!')
    
    ## Set THE TRANSACTION DATA FOR PROCESSING
    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_IVR_FACT AS
                SELECT F.SESS_KEY
                     , F.CALL_INTT_SQ_NBR
                     , F.CALL_STRT_TMSTMP
                     , F.CALL_END_TMSTMP
                     , F.AUTOM_NBR_ID
                     , F.TOLL_FREE_NBR
                     , F.PLW_POL_SYSKEY
                     , F.TRM_SQ_NBR
                     , P.PHONE_KEY
                 FROM (SELECT SESS_KEY
                            , CALL_INTT_SQ_NBR
                            , CALL_STRT_TMSTMP
                            , CALL_END_TMSTMP
                            , AUTOM_NBR_ID
                            , TOLL_FREE_NBR
                            , PLW_POL_SYSKEY
                            , TRM_SQ_NBR
                         FROM PI_RPM_RPMOPR_PROD.RPMOPR_PUB_V.IVR_CALL_FACT F
                        WHERE REGEXP_LIKE (TO_NUMBER(NULLIF (TRIM (REGEXP_REPLACE (COLLATE (AUTOM_NBR_ID, ''), '[^[:digit:]]', '')), '')), '^1?[0-9]{10,}$') = true
                          AND F.CALL_STRT_TMSTMP >= '2015-01-01'
                          AND F.CALL_INTT_SQ_NBR = 1
                      QUALIFY ROW_NUMBER () OVER (PARTITION BY SESS_KEY, CALL_STRT_TMSTMP ORDER BY CALL_STRT_TMSTMP DESC) = 1) F
                 LEFT JOIN MARTECH_T.PHONE P
                   ON TRIM(F.AUTOM_NBR_ID) = P.ORIG_PHONE_NUM;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)
    
    ## LINK THE ORIGINAL PHONE NMBER TO ALL POSSIBLE PHONE KEYS BASED ON CLEAN PHONE NUMBER
    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_IVR_PHONE_KEY_LINKAGE AS
                SELECT P.PHONE_KEY MAIN_PHONE_KEY
                     , ALLP.PHONE_KEY LNK_PHONE_KEY
                     , P.PHONE_NUM
                 FROM MARTECH_T.PHONE P
                 JOIN MARTECH_T.PHONE ALLP
                   ON P.PHONE_NUM = ALLP.PHONE_NUM
                  AND NULLIF (TRIM (P.PHONE_NUM), '') IS NOT NULL
                  AND P.INVALID_FMT_IND = 'N'
                ;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_IVR_FACT_PHONE_LINK AS
                SELECT CTF.SESS_KEY
                     , CTF.CALL_INTT_SQ_NBR
                     , CTF.CALL_STRT_TMSTMP
                     , CTF.CALL_END_TMSTMP
                     , CTF.PHONE_KEY
                     , PL.LNK_PHONE_KEY
                 FROM TEMP_SCHM.TMP_IVR_FACT CTF
                 JOIN TEMP_SCHM.TMP_IVR_PHONE_KEY_LINKAGE PL
                   ON CTF.PHONE_KEY = PL.MAIN_PHONE_KEY
                ;
               """
    ### Execute Query
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    ### Link on MDM_INDV
    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_IVR_FACT_MDM_INDV AS
                SELECT CTF.SESS_KEY
                     , CTF.CALL_INTT_SQ_NBR
                     , CTF.CALL_STRT_TMSTMP
                     , MI.INDIV_KEY
                     , 'MDM_INDV' AS INDIV_KEY_SOURCE_CD
                  FROM TEMP_SCHM.TMP_IVR_FACT_PHONE_LINK CTF
                  JOIN MARTECH_T.MDM_INDV MI
                    ON CTF.LNK_PHONE_KEY = COALESCE (MI.CELL_PHONE_KEY, MI.RES_PHONE_KEY, MI.MAIL_PHONE_KEY)
                   AND MI.INDIV_KEY IS NOT NULL 
               QUALIFY ROW_NUMBER () OVER (PARTITION BY CTF.SESS_KEY, CTF.CALL_STRT_TMSTMP
                                               ORDER BY CASE WHEN CTF.CALL_STRT_TMSTMP BETWEEN MI.ROW_STRT_TMSTMP AND MI.ROW_END_TMSTMP 
                                                             THEN 1 ELSE 2 
                                                         END
                                                      , MI.MDM_PERS_ID DESC NULLS LAST
                                                      , MI.FILE_ID DESC
                                                      , MI.RECORD_ID DESC) = 1;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    ### Link on policy
    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_IVR_FACT_POL_PRE AS
                SELECT CTF.SESS_KEY
                     , CTF.CALL_INTT_SQ_NBR
                     , CTF.CALL_STRT_TMSTMP
                     , CTF.PLW_POL_SYSKEY
                     , CTF.TRM_SQ_NBR
                  FROM TEMP_SCHM.TMP_IVR_FACT CTF
                 WHERE NOT EXISTS (SELECT 1
                                     FROM TEMP_SCHM.TMP_IVR_FACT_MDM_INDV FMI
                                    WHERE CTF.SESS_KEY = FMI.SESS_KEY
                                      AND CTF.CALL_STRT_TMSTMP = FMI.CALL_STRT_TMSTMP)
                   AND CTF.PLW_POL_SYSKEY IS NOT NULL;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_IVR_FACT_POL AS
                SELECT CTF.SESS_KEY
                     , CTF.CALL_INTT_SQ_NBR
                     , CTF.CALL_STRT_TMSTMP
                     , CTF.PLW_POL_SYSKEY
                     , CTF.TRM_SQ_NBR
                     , PST.INDIV_KEY
                     , 'PLW_SPERS_TERM_HS' AS INDIV_KEY_SOURCE_CD
                  FROM TEMP_SCHM.TMP_IVR_FACT_POL_PRE CTF
                  JOIN (SELECT PLW_POL_SYSKEY, TRM_SQ_NBR, INDIV_KEY, SPERS_ROLE_CD, PLW_CYC_DT, ROW_OFS_CYC_DT
                          FROM MARTECH_T.PLW_SPERS_TERM_HS
                         WHERE INDIV_KEY IS NOT NULL) PST
                    ON CTF.PLW_POL_SYSKEY = PST.PLW_POL_SYSKEY
                   AND CTF.TRM_SQ_NBR = PST.TRM_SQ_NBR
               QUALIFY ROW_NUMBER() OVER (PARTITION BY CTF.SESS_KEY, CTF.CALL_STRT_TMSTMP
                                              ORDER BY CASE WHEN CTF.CALL_STRT_TMSTMP BETWEEN PST.PLW_CYC_DT AND PST.ROW_OFS_CYC_DT THEN 1
                                                            ELSE 2
                                                        END
                                                     , CASE PST.SPERS_ROLE_CD
                                                            WHEN 'NI' THEN 1
                                                            WHEN 'IFS' THEN 2
                                                            WHEN 'NIS' THEN 3
                                                            WHEN 'VHDR' THEN 4
                                                            ELSE 5
                                                        END
                                                     , PST.PLW_POL_SYSKEY DESC
                                                     , PST.TRM_SQ_NBR DESC) = 1;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    ### Link on PLW_QUOTE_TRN_SPERS
    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_IVR_FACT_QUOTE_TRN_SPERS_PRE AS
                SELECT CTF.SESS_KEY
                     , CTF.CALL_INTT_SQ_NBR
                     , CTF.CALL_STRT_TMSTMP
                     , CTF.PHONE_KEY
                     , CTF.LNK_PHONE_KEY
                  FROM TEMP_SCHM.TMP_IVR_FACT_PHONE_LINK CTF
                 WHERE NOT EXISTS (SELECT 1
                                     FROM TEMP_SCHM.TMP_IVR_FACT_MDM_INDV FMI
                                    WHERE CTF.SESS_KEY = FMI.SESS_KEY
                                      AND CTF.CALL_STRT_TMSTMP = FMI.CALL_STRT_TMSTMP)
                   AND NOT EXISTS (SELECT 1
                                     FROM TEMP_SCHM.TMP_IVR_FACT_POL FP
                                    WHERE CTF.SESS_KEY = FP.SESS_KEY
                                      AND CTF.CALL_STRT_TMSTMP = FP.CALL_STRT_TMSTMP);
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_IVR_FACT_QUOTE_TRN_SPERS AS
                SELECT CTF.SESS_KEY
                     , CTF.CALL_INTT_SQ_NBR
                     , CTF.CALL_STRT_TMSTMP
                     , CTF.PHONE_KEY
                     , QTS.INDIV_KEY
                     , 'PLW_QUOTE_TRN_SPERS' AS INDIV_KEY_SOURCE_CD
                  FROM TEMP_SCHM.TMP_IVR_FACT_QUOTE_TRN_SPERS_PRE CTF
                  JOIN MARTECH_T.PLW_QUOTE_TRN_SPERS QTS
                    ON CTF.LNK_PHONE_KEY = COALESCE (QTS.MAIL_PHONE_KEY, QTS.RES_PHONE_KEY, QTS.MRPT_PHONE_KEY, QTS.RRPT_PHONE_KEY)
                   AND QTS.INDIV_KEY IS NOT NULL
                QUALIFY ROW_NUMBER () OVER (PARTITION BY CTF.SESS_KEY, CALL_STRT_TMSTMP
                                                ORDER BY CASE WHEN CTF.CALL_STRT_TMSTMP > QTS.TRM_SPERS_SRC_DT THEN 1 ELSE 2 END
                                                    , QTS.QUOTE_SYSKEY DESC
                                                    , QTS.QUOTE_SQ_NBR DESC
                                                    , QTS.QUOTE_SPERS_SYSKEY DESC
                                                    , QTS.FILE_ID DESC
                                                    , QTS.RECORD_ID DESC) = 1;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    ### Create Conformed table and get CMPGN_DIM_KEY
    sqlQuery = """
                CREATE OR REPLACE TABLE TEMP_SCHM.TMP_OPR_IVR_CALL_FACT AS
                SELECT CTF.*
                     , COALESCE (MI.INDIV_KEY, TFP.INDIV_KEY, TFS.INDIV_KEY) AS INDIV_KEY
                     , COALESCE (MI.INDIV_KEY_SOURCE_CD, TFP.INDIV_KEY_SOURCE_CD, TFS.INDIV_KEY_SOURCE_CD) AS INDIV_KEY_SOURCE_CD
                     , CMPGN.CMPGN_DIM_KEY
                  FROM TEMP_SCHM.TMP_IVR_FACT CTF
                  LEFT JOIN TEMP_SCHM.TMP_IVR_FACT_MDM_INDV MI
                    ON CTF.SESS_KEY = MI.SESS_KEY
                   AND CTF.CALL_STRT_TMSTMP = MI.CALL_STRT_TMSTMP
                  LEFT JOIN TEMP_SCHM.TMP_IVR_FACT_POL TFP
                    ON CTF.SESS_KEY = TFP.SESS_KEY
                   AND CTF.CALL_STRT_TMSTMP = TFP.CALL_STRT_TMSTMP
                  LEFT JOIN TEMP_SCHM.TMP_IVR_FACT_QUOTE_TRN_SPERS TFS
                    ON CTF.SESS_KEY = TFS.SESS_KEY
                   AND CTF.CALL_STRT_TMSTMP = TFS.CALL_STRT_TMSTMP
                  LEFT JOIN PI_RPSTRY_FMR_PROD.FMR_T.CMPGN
                    ON TRIM (CMPGN.CMPGN_TOLL_FREE_NBR) = TRIM (CTF.TOLL_FREE_NBR)
                   AND CTF.CALL_STRT_TMSTMP BETWEEN CMPGN.CMPGN_SQ_EFF_DT AND CMPGN.CMPGN_SQ_EXP_DT
                   AND UPPER (SUBSTRING (CMPGN.CMPGN_ID, 1, 2)) = 'TL'
                   AND CMPGN.CMPGN_ID_SQ_NBR = 0;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)
    
    sqlQuery = """
                TRUNCATE TABLE MARTECH_T.OPR_IVR_CALL_FACT;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

    sqlQuery = """
                INSERT INTO MARTECH_T.OPR_IVR_CALL_FACT (SESS_KEY, CALL_INTT_SQ_NBR, CALL_STRT_TMSTMP, CALL_END_TMSTMP, AUTOM_NBR_ID, TOLL_FREE_NBR
                                                       , PLW_POL_SYSKEY, TRM_SQ_NBR, PHONE_KEY, INDIV_KEY, INDIV_KEY_SOURCE_CD, CMPGN_DIM_KEY)
                SELECT SESS_KEY
                     , CALL_INTT_SQ_NBR
                     , CALL_STRT_TMSTMP
                     , CALL_END_TMSTMP
                     , AUTOM_NBR_ID
                     , TOLL_FREE_NBR
                     , PLW_POL_SYSKEY
                     , TRM_SQ_NBR
                     , PHONE_KEY
                     , INDIV_KEY
                     , INDIV_KEY_SOURCE_CD
                     , CMPGN_DIM_KEY
                  FROM TEMP_SCHM.TMP_OPR_IVR_CALL_FACT;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

## TRVES-491
elif queryId.upper() == 'BUILD_PARTY_CR_TABLE':
    print ('|| queryId Found : ' + str(queryId))
    print ('|| Executing ...!')
    
    ## DROP TABLE TBL_TMP_PARTY_CR
    sqlQuery = """
                DROP TABLE IF EXISTS MARTECH_LOAD.TBL_TMP_PARTY_CR;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)
    ## DROP TABLE TBL_TMP_PARTY_CR_FILTER
    sqlQuery = """
                DROP TABLE IF EXISTS MARTECH_LOAD.TBL_TMP_PARTY_CR_FILTER;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)
    
    ## PHYSICALIZE VW_PARTY_CR
    sqlQuery = """
                CREATE OR REPLACE TABLE MARTECH_LOAD.TBL_TMP_PARTY_CR AS
                SELECT O.*
                  FROM MARTECH_LOAD.VW_PARTY_CR o;
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)
    
    ## FILTER DATA TO ONLY CONTAIN DATA NOT SENT TO KB THAT SHOULD BE PUSHED TO POST KB
    sqlQuery = """
                CREATE OR REPLACE TABLE MARTECH_LOAD.TBL_TMP_PARTY_CR_FILTER AS
                SELECT CP.*
                  FROM MARTECH_LOAD.TBL_TMP_PARTY_CR CP
                  JOIN MARTECH_LOAD.META_SOURCE S
                    ON CP.SOURCE_ID = S.SOURCE_ID
                   AND CR_REKEY_FLAG = 'Y'
                   AND UPPER(file_type) = 'INCREMENTAL';
               """
    ### Execute Queries
    print ('|| query running: ' + str(sqlQuery))
    sqlQuery = text(sqlQuery)
    LoadEngine.execute(sqlQuery)

else:
     print ('|| QueryId not Found : ' + str (queryId))
     print ('|| Exit without execution!')
     exit (successCode)

print ('|| Completed Running queryId: ' + str(queryId))
print('|| -----')
print('|| ----------------SUCCESS----------------||')
print('|| -----')
exit (successCode)