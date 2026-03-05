#---------------------------------------------------------------------
# Name: run_data_extract_to_table.py 
#---------------------------------------------------------------------
# Purpose:  insert data into a table from an view
#------------------------------------------------------
# date       author   change
#------------------------------------------------------
# 0302/23  C.Palmer   Initial Verison for Snowflake
#------------------------------------------------------
#
#Import needed Utilities
import base64
import pandas as pd
import argparse
from sys import exit
import datetime
import boto3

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
completedStr = 'Complete'


###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-extract_name','--extract_name', help='The name of the extract in the META table named EXTRACT_CONFIG', required=True)
parser.add_argument('-batch_name','--batch_name', help='The batch name, probably daily_update', required=False)
args = parser.parse_args()

extract_name = args.extract_name
batch_name = args.batch_name

# Validate Required Fields
if extract_name is None:
    print('extract_name argument is required')
    exit(InvalidArgsCode)

if batch_name is None:
    batch_name = 'daily_update'

MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

###########################################  END ARGUMENT VALIDATION



###############################################################################################  START MAIN

print('||-------------run_data_extract_to_table.py--------------||')
print('||-----')

process_name = 'run_data_extract_to_table.py'

###########################################  START STANDARD BEGIN PROCESS LOG BLOCK
print('|| 0. Begin Process Log')
print('||-----')
print(('||     Process Name: ' + str(process_name) ))
print('||-----')

if process_name is None:
    print('|| Result: Failure')
    print('|| process_name argument is required - exiting')
    exit(InvalidArgsCode)

dbUser = getSqlConfig.getEnv('meta_user')
print(('|| connecting to database with user account: ' + dbUser))

process_id = lkp.getProcessIdByProcessName(MetaEngine, process_name)

print('||-----')
if process_id:
    print(('||     process_id: ' + str(process_id)))

if process_id is None or process_id == 'None':
    process_id = ins.insertProcess(MetaEngine, process_name, None, None, None, None, None, None, None)

if process_id is None:
    print('||     process_id is not set')
    exit(errorCode)

process_log_id = ins.insertProcessLog(MetaEngine, process_id, None, None, None, None, None, None, None, None, None, None, 'RUNNING', None, None)

print(('||     process_log_id: ' + str(process_log_id)))
print('||-----')

###########################################  END STANDARD BEGIN PROCESS LOG BLOCK

#Get attributes from Metadata needed for process
print('|| 1. Get Attributes of the Extract')
print('||-----')

#------------file Attribs
extractAttr = lkp.getExtractAttributesByName(MetaEngine,extract_name)
if extractAttr.shape[0] == 0:
    errorMSG = 'No Records Found in EXTRACT_CONFIG! Exiting...'
    print(('|| ' + errorMSG))
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)

extract_id = extractAttr.extract_id[0]
extract_type = extractAttr.extract_type[0]
object_schema = extractAttr.object_schema[0]
object_name = extractAttr.object_name[0]
sql_query = extractAttr.sqlquery[0]
target_schema = extractAttr.target_schema[0]
target_object = extractAttr.target_object[0]

#------------set things to upper if needed, removed the .upper() from above due to None having issues
if object_schema is not None:
    object_schema = object_schema.upper()
if object_name is not None:
    object_name = object_name.upper()
if target_schema is not None:
    target_schema = target_schema.upper()
if target_object is not None:
    target_object = target_object.upper()

#------------Handle Nulls and Blanks and Logic
if object_schema is None or object_schema == '':
    object_schema = 'NONE'
if object_name is None or object_name == '':
    object_name = 'NONE'
if target_schema is None or target_schema == '':
    target_schema = 'NONE'
if target_object is None or target_object == '':
    target_object = 'NONE'
if sql_query is None or sql_query == '':
    sql_query = 'NONE'

print(('||     extract_id: ' + str(extract_id)))
print(('||     extract_name = ' + str(extract_name)))
print(('||     extract_type = ' + str(extract_type)))
print(('||     process_name = ' + str(process_name)))
print(('||     process_id = ' + str(process_id)))
print(('||     object_schema = ' + str(object_schema)))
print(('||     object_name = ' + str(object_name)))
print(('||     target_schema = ' + str(target_schema)))
print(('||     target_object = ' + str(target_object)))
print(('||     sql_query = ' + str(sql_query)))
print('||-----')
print('|| 2. Verify Necessary Data for Extract Type')
print('||-----')

# Check for extract_type = 'TABLE'
if extract_type.upper() != 'TABLE':
    errorMSG = 'Extract Type of TABLE required! Exiting...'
    print(('|| ' + errorMSG))
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)

# Check for target_schema/name


print(('||     batch_name: ' + str(batch_name)))
print('||-----')
print('|| 3. Get Attributes of the Batch')
print('||-----')
batchAttr = lkp.getActiveBatchRecordByBatchName(MetaEngine, batch_name)
if batchAttr.shape[0] == 0:
    errorMSG = 'No Active Records Found in BATCH! Exiting...'
    print(('|| ' + errorMSG))
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)

batch_id = batchAttr.batch_id[0]

#------------Print
print(('||     batch_id = ' + str(batch_id)))


#------------
print('|| 4. Build SQL Command')
print('||-----')

if object_name == 'NONE':
  myFrom = '(' + sql_query + ')'
else:
  myFrom = object_schema + '.' + object_name

target = target_schema + '.' + target_object


sqlQuery = 'INSERT INTO ' + target + ' SELECT * FROM ' + myFrom + ';'

print('|| SQL Query: ' + str(sqlQuery))
print('||-----')

#------------
print('|| 5. Determine Record Count')
print('||-----')

record_count = ld.getRecordCount(LoadEngine=LoadEngine, sqlquery=myFrom)

#------------
print('|| 6. Insert Into EXTRACT_DATA_FILE')
print('||-----')
extract_file_id = ins.insert_extract_data_file(MetaEngine, extract_id, batch_id, target, 'REGISTERED', record_count)

#------------
print('|| 7. Execute Extract Statement')
print('||-----')

#Returns a string
result = ld.execLoadDBQuery(LoadEngine,sqlQuery)
print('|| Result: ' + str(result))
print('||-----')

#------------
print('|| 8. Update EXTRACT_DATA_FILE')
print('||-----')
upd.update_extract_data_file(MetaEngine, extract_file_id, extract_id, batch_id, 'EXPORTED', record_count)

###########################################  START STANDARD END PROCESS LOG BLOCK
print('|| 99. End Process Log')
print('||-----')
print(('||     process_name: ' + str(process_name) ))
print(('||     process_log_id: ' + str(process_log_id)))
print(('||     record_count: ' + str(record_count)))
print('||-----')

process_status = completedStr
process_message = completedStr + ': ' + process_name + ' for Extract (' + extract_name + ')'

#Returns a string
updateCount = upd.updateProcessLog(MetaEngine=MetaEngine, process_log_id=process_log_id, inserted_rows=record_count, status=process_status,
    status_message=process_message, batch_id=batch_id)

if updateCount != 1:
    print('|| Result: Failure')
    print('|| No process log was updated.')
    exit(errorCode)
else:
    print(('|| Result: ' + str(updateCount)))

###########################################  END STANDARD END PROCESS LOG BLOCK

print('||-----')
print('||----------------SUCCESS----------------||')
print('||-----')

###############################################################################################  END MAIN
