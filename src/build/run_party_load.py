# $Id: run_party_load.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $
##################
# SVN Properties #
##################
# $Rev: 1418 $
# $Author: PCLC0\ttran $
# $Date: 2019-12-17 12:28:34 -0500 (Tue, 17 Dec 2019) $
##################
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-06-23    Updated - removed opsFileUtil, Added cr_type logic
#  Y. Tawk   2022-01-30    Update variable name user to met_user
#------------------------------------------------------------------------------
#------------------------------------------------------------------------------
"""
    Name:
        run_party_load.py

    Objectives:
        Help you build out the party objects

    Args:
       batch_name (str, optional):  The batch name, probably should be daily_update
       schema_name (str, optional):  The schema name, probably should be set to stg

    Returns:
        Nothing returned.

    Raises:
       No exceptions raised.

    Problem:
        Contact Tam or Mike or Rich

    Process Flow:
        1. VW_STG_KB_[HYGIENE/MATCH]_OUTPUT built from stg.STG_KB_[HYGIENE/MATCH]_OUTPUT_0* (run_create_view)
        2. VW__PARTY_CR_INC built from VW_STG_KB_[HYGIENE/MATCH]_OUTPUT tables (one-time built)
        3. VW_PARTY_CR_TMP built from vw__party_cr_inc + process_log_id's (run_party_load)
        4. PARTY_CR_NNNNN built from VW_PARTY_CR_TMP (run_party_load)
        5. VW_PARTY_CR_BATCH built from PARTY_CR_NNNNN (run_create_view - party_cr_batch view type, daily_update batch type)
        6. VW_PARTY_CR built from PARTY_CR_NNNNN WHERE file_id IN (....) (run_create_view - party_cr viewtype)
        7. VW_[MDB_TABLE] built from stg.VW_STG_[MDB_TABLE] + stg.VW_PARTY_CR_BATCH when CR flag = Y (run_target_load)
        8. [MDB_TABLE] table built from passing VW__[MDB_TABLE] into DMC processes (run_target_load)

"""

###########################################  START HEADER
#Import needed Utilities
import pandas as pd
import argparse
from sys import exit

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
#import opsFileUtil as f

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

###########################################  END HEADER


###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-batch_name','--batch_name', help='Description', required=False)
parser.add_argument('-schema_name','--schema_name', help='Description', required=False)
args = parser.parse_args()

batch_name = args.batch_name
schema_name = args.schema_name

#Validate Required Fields
if batch_name is None:
    batch_name = 'daily_update'
if schema_name is None:
    schema_name = 'STG'

MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine
party_view = getLoadConfig.getEnv('party_view')
if party_view[:5] == 'ERROR':
    party_view = 'VW__PARTY_CR_INC'

cr_type = getLoadConfig.getEnv('cr_type')
if cr_type is None:
    cr_type = 'EE'
else:
    cr_type = str(cr_type).upper()


###########################################  END ARGUMENT VALIDATION




###############################################################################################  START MAIN

print('||-------------run_party_load.py--------------||')
print('||-----')

process_name = 'run_party_load.py'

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

#------------Get Party cR Details
print('|| 1. Get Party cR Details')
print('||-----')

#------------Party Details
fileAttr = lkp.getPartyDetails(MetaEngine, batch_name, cr_type)
if fileAttr.shape[0] == 0:
    errorMSG = 'No Records Found in DATA_FILE for Party cR Output! Exiting...'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)

file_id = fileAttr.file_id[0]
batch_id = fileAttr.batch_id[0]

if batch_name == 'suppression_batch':
    table_append = '_SUPPRESS'
else:
    table_append = ''

table_name = 'PARTY_CR_' + str(file_id).zfill(7) + str(table_append)


#------------Print Variables
print('||     file_id = ' + str(file_id))
print('||     batch_id = ' + str(batch_id))
print('||     table_name = ' + str(table_name))
print('||     schema_name = ' + str(schema_name))
print('||-----')


#------------Create a View with Process Logs
print('|| 2. Create a View with Process Logs')
print('||-----')

view_name = 'VW_PARTY_CR_TMP' + table_append
sqlQuery = ld.getPartyViewCreate(schema_name, table_append, process_log_id, view_name)
print('|| SQL Query: ' + str(sqlQuery.strip()))
print('||-----')

result = ld.execLoadDBQuery(LoadEngine, sqlQuery)

print('|| Result: ' + str(result))
print('||-----')


#------------Create Table from View
print('|| 3. Create Table from View')
print('||-----')

sqlQuery = ld.getPartyTableCreate(schema_name, view_name, table_name)
print('|| SQL Query: ' + str(sqlQuery.strip()))
print('||-----')

result = ld.execLoadDBQuery(LoadEngine, sqlQuery)

print('|| Result: ' + str(result))
print('||-----')


print('|| 4. Get Table Count')
print('||-----')

sqlQuery = """
    SELECT COUNT(*) as table_cnt FROM """ + schema_name + """.""" + table_name + """
"""
print('|| SQL Query: ' + str(sqlQuery.strip()))
print('||-----')

result = pd.read_sql(sqlQuery, LoadEngine)
table_cnt = result.table_cnt[0]

print('|| Result: Table Count = ' + str(table_cnt))
print('||-----')


print('|| 5. Drop Temp Table')
print('||-----')

result = ld.execViewDrop(LoadEngine, schema_name, view_name)

print('|| Result: ' + str(result))
print('||-----')


###########################################  START STANDARD END PROCESS LOG BLOCK
print('|| 99. End Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name)) 
print('||     process_log_id: ' + str(process_log_id))
print('||-----')

process_status = completedStr
process_message = completedStr + ': ' + process_name + ' for Party cR (' + table_name + ')'

#Returns a string
updateCount = upd.updateProcessLog(MetaEngine, process_log_id, None, None, None, None,
    None, None, None, table_cnt, None, None, None, process_status,
    process_message, batch_id)

if updateCount != 1:
    print('|| Result: Failure')
    print('|| No process log was updated.')
    exit(errorCode)
else:
    print('|| Result: ' + str(updateCount))

###########################################  END STANDARD END PROCESS LOG BLOCK

if table_cnt == 0:
    print('||-----')
    print('||-----------NO RECORDS LOADED-----------||')
    print('||----------------FAILURE----------------||')
    print('||-----')
    exit(errorCode)
else:
    print('||-----')
    print('||----------------SUCCESS----------------||')
    print('||-----')

###############################################################################################  END MAIN

