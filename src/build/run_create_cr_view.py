#------------------------------------------------------
#-- run_create_cr_view.py
#--
#-- creates views on the cr output tables
#     this output tables need to be filtered by the batch_id 
#     from the crkb process (snowflake interface)
# 
#   arguments:
#   tgt_database - (required) cr datashare output database  
#   tgt_schema   - (required) cr datashare output schema  
#   view_schema  - (optional) default STG
#   canadian     - (optional) Y/N on building CA views - default N
#   geocode      - (optional) Y/N on building GeoCode views - default N
#   batch_name   - (optional) batch name your running - default "daily_update"
#   
#   views created
#   -------------
#   VW_CRKB_INPUT_HYGIENE_OUTPUT_US   on HYGIENE_OUTPUT_US
#   VW_CRKB_INPUT_MATCH_OUTPUT_US     on MATCH_OUTPUT_US
#   VW_CRKB_INPUT_DQ_REPORTS          on DQ_REPORTS
#   VW_CRKB_INPUT_HYGIENE_OUTPUT_CA   on HYGIENE_OUTPUT_CA
#   VW_CRKB_INPUT_MATCH_OUTPUT_CA     on MATCH_OUTPUT_CA
#   VW_CRKB_INPUT_GEOCODE_OUTPUT_US   on GEOCODE_OUTPUT_US
#------------------------------------------------------
# date       author   change
#------------------------------------------------------
# 5/17/23  C.Palmer   Initial Verison for Snowflake
#------------------------------------------------------

###########################################  START HEADER
#Import needed Utilities
import pandas as pd
import argparse
from sys import exit
import datetime
from sqlalchemy import text

#Import ETL Framework Libraries
#   ETL DB
import getSqlConfig
#   Load DB
import getLoadConfig
#   ETL Meta Libraries
import opsLookupUtil as lkp
import opsInsertUtil as ins
import opsUpdateUtil as upd
#   Load Libraries
import opsLoadUtil as ld

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

###########################################  END HEADER
###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-tgt_database','--tgt_database', help='Target Database', required=True)
parser.add_argument('-tgt_schema','--tgt_schema', help='Target Schema', required=True)
parser.add_argument('-view_schema','--view_schema', help='View schema', required=False)
parser.add_argument('-canadian','--canadian', help='canadian Y/N', required=False)
parser.add_argument('-geocode','--geocode', help='geocode Y/N', required=False)
parser.add_argument('-batch_name','--batch_name', help='Description', required=False)
args = parser.parse_args()

tgt_database = args.tgt_database
tgt_schema = args.tgt_schema
view_schema = args.view_schema
batch_name = args.batch_name
canadian_flag = args.canadian
geocode_flag = args.geocode

#Validate Required Fields
if tgt_database is None:
    print('tgt_database argument is required')
    exit(InvalidArgsCode)

if tgt_schema is None:
    print('tgt_schema argument is required')
    exit(InvalidArgsCode)

if batch_name is None:
    batch_name = 'daily_update'

if view_schema is None:
    view_schema = 'STG'

if canadian_flag is None:
    canadian_flag = 'N'

if geocode_flag is None:
    geocode_flag = 'N'


MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

###############################################################################################  START MAIN

print('||---------run_create_cr_view.py----------||')
print('||-----')

process_name = 'run_create_cr_view.py'

###########################################  START STANDARD BEGIN PROCESS LOG BLOCK
print('|| 0. Begin Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name))
print('||-----')

if process_name is None:
    print('|| Result: Failure')
    print('|| process_name argument is required - exiting')
    exit(InvalidArgsCode)

dbUser = getSqlConfig.getEnv('meta_user')
print('|| connecting to database with user account: ' + dbUser)

process_id = lkp.getProcessIdByProcessName(MetaEngine, process_name)

print('||-----')
if process_id:
    print('||     process_id: ' + str(process_id))

if process_id is None or process_id == 'None':
    process_id = ins.insertProcess(MetaEngine, process_name, None, None, None, None, None, None, None)

if process_id is None:
    print('||     process_id is not set')
    exit(errorCode)

process_log_id = ins.insertProcessLog(MetaEngine, process_id, None, None, None, None, None, None, None, None, None, None, 'RUNNING', None, None)

print('||     process_log_id: ' + str(process_log_id))
print('||-----')

###########################################  END STANDARD BEGIN PROCESS LOG BLOCK
#------------batch Attribs
batchAttr = lkp.getActiveBatchRecordByBatchName(MetaEngine, batch_name)
if batchAttr.shape[0] == 0:
    errorMSG = 'No Records Found in BATCH! Exiting...'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)

batch_id = batchAttr.batch_id[0]

#------------ Print Args
print('||     tgt_database = ' + str(tgt_database))
print('||     tgt_schema = ' + str(tgt_schema))
print('||     view_schema = ' + str(view_schema))
print('||     batch_id = ' + str(batch_id))
print('||     batch_name = ' + str(batch_name))
print('||     canadian_flag = ' + str(canadian_flag))
print('||     geocode_flag = ' + str(geocode_flag))

search_id = str(batch_id) + 'R'
print('||     search_id = ' + str(search_id))

print('|| 1. Get cRKB Batch ID')
print('||-----')

sqlQuery = """SELECT batch_id 
              FROM {0}.{1}.JOB_STATUS
              WHERE STARTSWITH(BATCH_ID,'{2}')
              AND STATUS = 'RESULTS_UPLOADED'
              ORDER BY UPDATED DESC
           """.format(tgt_database, tgt_schema, search_id)

print('|| SQL Statement: ' + str(sqlQuery.strip()))
print('||-----')

print('|| 2. Execute Statement')
print('||-----')

fp = pd.read_sql(text(sqlQuery), LoadEngine)
if fp.shape[0] == 0:
    errorMSG = 'No Record Found in CRKB JOB_STATUS for BATCH! Exiting...'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)
    

cr_batch_id = str(fp.batch_id[0])
print('||-----')
print('|| Result: ' + str(cr_batch_id))
print('||-----')


# --------------------------------------------------------
#   VW_CRKB_INPUT_MATCH_OUTPUT_US     on MATCH_OUTPUT_US
# --------------------------------------------------------
view_name = 'VW_CRKB_INPUT_MATCH_OUTPUT_US'
tgt_object = 'MATCH_OUTPUT_US'

print('|| 3. Build Create View Statement - ' + str(view_name))
print('||-----')

sqlQuery = """

        CREATE OR REPLACE VIEW """ + view_schema + """.""" + view_name + """
        AS SELECT * 
        FROM """ + tgt_database + """.""" + tgt_schema + """.""" + tgt_object + """
        WHERE batch_id = '""" + cr_batch_id + """'"""


print('|| SQL Statement: ' + str(sqlQuery.strip()))
print('||-----')

print('|| 4. Execute Create View Statement - ' + str(view_name))
print('||-----')

result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

print('||-----')
print('|| Result: ' + str(result))
print('||-----')

# --------------------------------------------------------
#   VW_CRKB_INPUT_HYGIENE_OUTPUT_US   on HYGIENE_OUTPUT_US
# --------------------------------------------------------
view_name = 'VW_CRKB_INPUT_HYGIENE_OUTPUT_US'
tgt_object = 'HYGIENE_OUTPUT_US'

print('|| 3. Build Create View Statement - ' + str(view_name))
print('||-----')

sqlQuery = """

        CREATE OR REPLACE VIEW """ + view_schema + """.""" + view_name + """
        AS SELECT * 
        FROM """ + tgt_database + """.""" + tgt_schema + """.""" + tgt_object + """
        WHERE batch_id = '""" + cr_batch_id + """'"""


print('|| SQL Statement: ' + str(sqlQuery.strip()))
print('||-----')

print('|| 4. Execute Create View Statement - ' + str(view_name))
print('||-----')

result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

print('||-----')
print('|| Result: ' + str(result))
print('||-----')

# --------------------------------------------------------
#   VW_CRKB_INPUT_DQ_REPORTS          on DQ_REPORTS
# --------------------------------------------------------
view_name = 'VW_CRKB_INPUT_DQ_REPORTS'
tgt_object = 'DQ_REPORTS'

print('|| 3. Build Create View Statement - ' + str(view_name))
print('||-----')

sqlQuery = """

        CREATE OR REPLACE VIEW """ + view_schema + """.""" + view_name + """
        AS SELECT * 
        FROM """ + tgt_database + """.""" + tgt_schema + """.""" + tgt_object + """
        WHERE batch_id = '""" + cr_batch_id + """'"""


print('|| SQL Statement: ' + str(sqlQuery.strip()))
print('||-----')

print('|| 4. Execute Create View Statement - ' + str(view_name))
print('||-----')

result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

print('||-----')
print('|| Result: ' + str(result))
print('||-----')

if canadian_flag.upper() == 'Y':
    # --------------------------------------------------------
    #   VW_CRKB_INPUT_MATCH_OUTPUT_CA     on MATCH_OUTPUT_CA
    # --------------------------------------------------------
    view_name = 'VW_CRKB_INPUT_MATCH_OUTPUT_CA'
    tgt_object = 'MATCH_OUTPUT_CA'
    
    print('|| 3. Build Create View Statement - ' + str(view_name))
    print('||-----')

    sqlQuery = """

        CREATE OR REPLACE VIEW """ + view_schema + """.""" + view_name + """
        AS SELECT * 
        FROM """ + tgt_database + """.""" + tgt_schema + """.""" + tgt_object + """
        WHERE batch_id = '""" + cr_batch_id + """'"""


    print('|| SQL Statement: ' + str(sqlQuery.strip()))
    print('||-----')

    print('|| 4. Execute Create View Statement - ' + str(view_name))
    print('||-----')

    result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

    print('||-----')
    print('|| Result: ' + str(result))
    print('||-----')


    # --------------------------------------------------------
    #   VW_CRKB_INPUT_HYGIENE_OUTPUT_CA   on HYGIENE_OUTPUT_CA
    # --------------------------------------------------------
    view_name = 'VW_CRKB_INPUT_HYGIENE_OUTPUT_CA'
    tgt_object = 'HYGIENE_OUTPUT_CA'
    
    print('|| 3. Build Create View Statement - ' + str(view_name))
    print('||-----')

    sqlQuery = """

        CREATE OR REPLACE VIEW """ + view_schema + """.""" + view_name + """
        AS SELECT * 
        FROM """ + tgt_database + """.""" + tgt_schema + """.""" + tgt_object + """
        WHERE batch_id = '""" + cr_batch_id + """'"""


    print('|| SQL Statement: ' + str(sqlQuery.strip()))
    print('||-----')

    print('|| 4. Execute Create View Statement - ' + str(view_name))
    print('||-----')

    result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

    print('||-----')
    print('|| Result: ' + str(result))
    print('||-----')

if geocode_flag.upper() == 'Y':
    # --------------------------------------------------------
    #   VW_CRKB_INPUT_GEOCODE_OUTPUT_US   on GEOCODE_OUTPUT_US
    # --------------------------------------------------------
    view_name = 'VW_CRKB_INPUT_GEOCODE_OUTPUT_US'
    tgt_object = 'GEOCODE_OUTPUT_US'

    print('|| 3. Build Create View Statement - ' + str(view_name))
    print('||-----')

    sqlQuery = """

        CREATE OR REPLACE VIEW """ + view_schema + """.""" + view_name + """
        AS SELECT * 
        FROM """ + tgt_database + """.""" + tgt_schema + """.""" + tgt_object + """
        WHERE batch_id = '""" + cr_batch_id + """'"""


    print('|| SQL Statement: ' + str(sqlQuery.strip()))
    print('||-----')

    print('|| 4. Execute Create View Statement - ' + str(view_name))
    print('||-----')

    result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

    print('||-----')
    print('|| Result: ' + str(result))
    print('||-----')


###########################################  START STANDARD END PROCESS LOG BLOCK
print('|| 99. End Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name))
print('||     process_log_id: ' + str(process_log_id))
print('||-----')

process_status = completedStr
process_message = completedStr + ': ' + process_name + ' for ' + view_schema + '.' + view_name + ' on object= ' + tgt_database + '.' + tgt_schema + '.' + tgt_object

#Returns a string
updateCount = upd.updateProcessLog(MetaEngine, process_log_id, None, None, None, None,
    None, None, None, None, None, None, None, process_status,
    process_message, batch_id)

if updateCount != 1:
    print('|| Result: Failure')
    print('|| No process log was updated.')
    exit(errorCode)
else:
    print('|| Result: ' + str(updateCount))

###########################################  END STANDARD END PROCESS LOG BLOCK

print('||-----')
print('||----------------SUCCESS----------------||')
print('||-----')

###############################################################################################  END MAIN

